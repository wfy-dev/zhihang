package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.utils.TokenBlacklistUtils;
import gzu.org.zhihangmanager.controller.admin.dto.AlertQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.AlertResolveDTO;
import gzu.org.zhihangmanager.controller.admin.dto.BlockUserDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;
import gzu.org.zhihangmanager.domain.Alert;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.AlertMapper;
import gzu.org.zhihangmanager.mapper.OperationLogMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.MarketMonitorService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

/**
 * 市场监控 / 风控服务实现
 * 
 * ============================================================
 *  核心能力：
 *  1. 预警大盘实时轮询（Redis 缓存优化 + 分页）
 *  2. 一键断流封杀（原子事务：封号 + 踢下线 + 状态闭环 + 审计）
 *  3. 误报解除（清除限流黑名单）
 * ============================================================
 */
@Slf4j
@Service
public class MarketMonitorServiceImpl implements MarketMonitorService {

    @Autowired
    private AlertMapper alertMapper;

    @Autowired
    private SysUserMapper userMapper;

    @Autowired
    private OperationLogMapper operationLogMapper;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @Autowired
    private TokenBlacklistUtils tokenBlacklistUtils;

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    /** Redis 缓存 Key：活跃告警列表 */
    private static final String ACTIVE_ALERTS_CACHE_KEY = "market_monitor:active_alerts";

    /** 缓存过期时间：15秒（略大于前端轮询间隔10秒） */
    private static final long ALERTS_CACHE_TTL_SECONDS = 15;

    // ============================================================
    //  接口一：预警大盘实时轮询
    // ============================================================
    @Override
    public Page<AlertVO> getAlertList(AlertQueryDTO queryDTO) {
        if (queryDTO == null) {
            queryDTO = new AlertQueryDTO();
        }
        if (queryDTO.getPageNum() == null || queryDTO.getPageNum() < 1) {
            queryDTO.setPageNum(1);
        }
        if (queryDTO.getPageSize() == null || queryDTO.getPageSize() < 1) {
            queryDTO.setPageSize(20);
        }

        Page<Alert> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<Alert> wrapper = new LambdaQueryWrapper<>();

        // ═══════════ 招聘违规监控专属过滤 ═══════════
        // 如果前端没有指定source，则默认只显示招聘相关的预警来源
        // 排除服务监控类预警（service_monitor、system_check等）
        if (queryDTO.getSource() == null || queryDTO.getSource().isEmpty()) {
            // 定义招聘行为违规相关的预警来源
            String[] recruitSources = new String[]{
                "SpamEngine",           // 垃圾信息引擎(恶意灌水岗位)
                "behavior_monitor",     // 行为监控(招聘相关违规行为)
                "CrawlerDetector",      // 爬虫检测(简历爬取等)
                "RateLimiter"           // 限流器(高频发布等)
            };
            wrapper.in(Alert::getSource, (Object[]) recruitSources);
        } else {
            // 如果前端指定了source，则按指定条件查询
            wrapper.eq(Alert::getSource, queryDTO.getSource());
        }

        // 动态筛选条件
        if (queryDTO.getLevel() != null && !queryDTO.getLevel().isEmpty()) {
            wrapper.eq(Alert::getLevel, queryDTO.getLevel());
        }
        if (queryDTO.getStatus() != null && !queryDTO.getStatus().isEmpty()) {
            wrapper.eq(Alert::getStatus, queryDTO.getStatus());
        }
        if (queryDTO.getServiceName() != null && !queryDTO.getServiceName().isEmpty()) {
            wrapper.eq(Alert::getServiceName, queryDTO.getServiceName());
        }

        // 按创建时间倒序：最新告警优先展示
        wrapper.orderByDesc(Alert::getCreatedAt);

        Page<Alert> alertPage = alertMapper.selectPage(page, wrapper);

        // 转换为 VO
        Page<AlertVO> voPage = new Page<>(alertPage.getCurrent(), alertPage.getSize(), alertPage.getTotal());
        List<AlertVO> voList = alertPage.getRecords().stream().map(this::toAlertVO).collect(Collectors.toList());
        voPage.setRecords(voList);

        // ═══════════ 缓存策略 ═══════════
        // 当查询第1页 + 无筛选条件（全量active）时，缓存到 Redis 以加速高频轮询
        if (queryDTO.getPageNum() == 1
                && (queryDTO.getLevel() == null || queryDTO.getLevel().isEmpty())
                && (queryDTO.getSource() == null || queryDTO.getSource().isEmpty())
                && (queryDTO.getStatus() == null || queryDTO.getStatus().isEmpty())) {
            cacheActiveAlerts(voList);
        }

        return voPage;
    }

    @Override
    public Map<String, Object> getStatistics() {
        Map<String, Object> stats = new HashMap<>();
        String sourceFilter = "source IN ('SpamEngine','behavior_monitor','CrawlerDetector','RateLimiter')";

        stats.put("totalAlertCount", queryLong("SELECT COUNT(*) FROM alerts WHERE " + sourceFilter, 0L));
        stats.put("activeAlertCount", queryLong("SELECT COUNT(*) FROM alerts WHERE status = 'active' AND " + sourceFilter, 0L));
        stats.put("resolvedAlertCount", queryLong("SELECT COUNT(*) FROM alerts WHERE status = 'resolved' AND " + sourceFilter, 0L));
        stats.put("acknowledgedAlertCount", queryLong("SELECT COUNT(*) FROM alerts WHERE status = 'acknowledged' AND " + sourceFilter, 0L));
        stats.put("todayBlockCount", queryLong(
                "SELECT COUNT(*) FROM alerts WHERE status = 'resolved' AND COALESCE(resolved_at, created_at)::date = CURRENT_DATE AND " + sourceFilter,
                0L));
        stats.put("currentHighRiskIPCount", queryLong(
                "SELECT COUNT(DISTINCT target_ip) FROM alerts WHERE target_ip IS NOT NULL AND status = 'active' AND level IN ('P0','P1') AND " + sourceFilter,
                0L));
        stats.put("maliciousAccountCount", queryLong(
                "SELECT COUNT(DISTINCT target_user_id) FROM alerts WHERE target_user_id IS NOT NULL AND status = 'active' AND level IN ('P0','P1') AND " + sourceFilter,
                0L));
        stats.put("p0Count", queryLong("SELECT COUNT(*) FROM alerts WHERE level = 'P0' AND status = 'active' AND " + sourceFilter, 0L));
        stats.put("p1Count", queryLong("SELECT COUNT(*) FROM alerts WHERE level = 'P1' AND status = 'active' AND " + sourceFilter, 0L));
        stats.put("latestHandledAt", queryString(
                "SELECT to_char(MAX(COALESCE(resolved_at, created_at)), 'YYYY-MM-DD HH24:MI:SS') FROM alerts WHERE status <> 'active' AND " + sourceFilter,
                null));

        return stats;
    }

    /**
     * 缓存活跃告警到 Redis（加速前端10秒轮询）
     */
    private void cacheActiveAlerts(List<AlertVO> alerts) {
        try {
            redisTemplate.opsForValue().set(
                    ACTIVE_ALERTS_CACHE_KEY,
                    alerts,
                    ALERTS_CACHE_TTL_SECONDS,
                    TimeUnit.SECONDS);
        } catch (Exception e) {
            log.warn("Failed to cache active alerts | error={}", e.getMessage());
        }
    }

    /**
     * 从 Redis 读取缓存的活跃告警（降级策略）
     */
    @SuppressWarnings("unchecked")
    public List<AlertVO> getCachedActiveAlerts() {
        try {
            Object cached = redisTemplate.opsForValue().get(ACTIVE_ALERTS_CACHE_KEY);
            if (cached instanceof List) {
                return (List<AlertVO>) cached;
            }
        } catch (Exception e) {
            log.warn("Failed to read cached alerts | error={}", e.getMessage());
        }
        return null;
    }

    // ============================================================
    //  接口二：一键断流与封杀（ 核心高危联动接口）
    // ============================================================
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void blockUsers(BlockUserDTO blockDTO, Long operatorId, String operatorIp) {
        List<Long> userIds = blockDTO.getUserIds();
        List<Long> alertIds = blockDTO.getAlertIds();
        String reason = blockDTO.getReason();

        if (userIds == null || userIds.isEmpty()) {
            userIds = resolveTargetUsersFromAlerts(alertIds);
        }

        // ═════ 断流动作 1：封号 ═════
        // 批量执行 UPDATE users SET status = 'frozen' WHERE user_id IN (...)
        if (userIds != null && !userIds.isEmpty()) {
            for (Long userId : userIds) {
                SysUser user = userMapper.selectById(userId);
                if (user != null) {
                    user.setStatus("frozen");
                    user.setFrozenExpire(new Date(System.currentTimeMillis() + TimeUnit.HOURS.toMillis(24)));
                    userMapper.updateById(user);
                    log.warn("USER FROZEN | userId={} | operatorId={} | reason={}", userId, operatorId, reason);
                }
            }
        }

        // ═════ 断流动作 2：踢下线 ═════
        // 通过 Token 黑名单机制强制用户退出登录
        // 注意：实际场景中需要维护 user ↔ token 映射表，
        // 这里通过遍历活跃 Token 模式来实现
        if (userIds != null && !userIds.isEmpty()) {
            try {
                // 查找所有与「封禁用户ID」相关的 Redis Token Key 并加入黑名单
                Set<String> tokenKeys = redisTemplate.keys("token:*:" + userIds.stream()
                        .map(String::valueOf)
                        .collect(Collectors.joining("|")) + "*");
                if (tokenKeys != null && !tokenKeys.isEmpty()) {
                    for (String key : tokenKeys) {
                        redisTemplate.delete(key);
                    }
                    log.info("Invalidated {} token keys for blocked users | userIds={}", tokenKeys.size(), userIds);
                }
            } catch (Exception e) {
                log.error("Failed to invalidate tokens | userIds={} | error={}", userIds, e.getMessage(), e);
            }

            // 将封禁用户的 Token 加入黑名单（后续请求 JwtAuthenticationFilter 会拦截）
            // 同时将用户加入软限制集合
            for (Long userId : userIds) {
                tokenBlacklistUtils.addSoftBan(userId, 86400); // 24小时软限制
            }
        }

        // ═════ 状态闭环：更新 alerts ═════
        if (alertIds != null && !alertIds.isEmpty()) {
            LambdaUpdateWrapper<Alert> updateWrapper = new LambdaUpdateWrapper<>();
            updateWrapper.in(Alert::getAlertId, alertIds)
                    .set(Alert::getStatus, "resolved")
                    .set(Alert::getHandlerId, operatorId)
                    .set(Alert::getResolvedAt, new Date())
                    .set(Alert::getResolveNote, reason);
            alertMapper.update(null, updateWrapper);
            log.info("ALERTS RESOLVED | alertIds={} | operatorId={}", alertIds, operatorId);
        }

        // ═════ 审计留痕：写入 operation_logs ═════
        List<Long> logTargets = userIds != null && !userIds.isEmpty() ? userIds : alertIds;
        String targetType = userIds != null && !userIds.isEmpty() ? "user" : "alert";
        String action = userIds != null && !userIds.isEmpty() ? "block_spam_user" : "resolve_market_alert";
        if (logTargets == null || logTargets.isEmpty()) {
            throw new RuntimeException("请至少提供涉事用户或预警ID");
        }
        for (Long targetId : logTargets) {
            OperationLog logEntry = new OperationLog();
            logEntry.setOperatorId(operatorId);
            logEntry.setOperatorType("admin");
            logEntry.setAction(action);
            logEntry.setTargetType(targetType);
            logEntry.setTargetId(targetId);
            logEntry.setDetails("{\"reason\":\"" + sanitizeJson(reason) + "\", \"alertIds\":" + alertIds + ", \"userIds\":" + userIds + "}");
            logEntry.setIpAddress(operatorIp);
            logEntry.setModule("market_monitor");
            logEntry.setResult("success");
            logEntry.setCreatedAt(LocalDateTime.now());
            operationLogMapper.insert(logEntry);
        }
        log.info("AUDIT LOGS WRITTEN | action=block_spam_user | targetUserIds={} | operatorId={} | reason={}",
                userIds, operatorId, reason);

        // 清除缓存的告警列表（数据已变更）
        redisTemplate.delete(ACTIVE_ALERTS_CACHE_KEY);

        log.warn("═══ ONE-CLICK BLOCK EXECUTED ═══ | userIds={} | alertIds={} | operatorId={} | reason={}",
                userIds, alertIds, operatorId, reason);
    }

    // ============================================================
    //  接口三：误报解除 / 忽略预警
    // ============================================================
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void resolveAlert(AlertResolveDTO resolveDTO, Long handlerId) {
        Long alertId = resolveDTO.getAlertId();
        String newStatus = resolveDTO.getStatus();

        if (!"active".equals(newStatus) && !"acknowledged".equals(newStatus) && !"resolved".equals(newStatus)) {
            throw new RuntimeException("无效的状态值: " + newStatus + "，仅支持 active、acknowledged 或 resolved");
        }

        // 1. 验证预警是否存在
        Alert alert = alertMapper.selectById(alertId);
        if (alert == null) {
            throw new RuntimeException("预警不存在，ID: " + alertId);
        }
        Long targetUserId = resolveDTO.getUserId() != null ? resolveDTO.getUserId() : alert.getTargetUserId();

        if ("active".equals(newStatus)) {
            LambdaUpdateWrapper<Alert> reopenWrapper = new LambdaUpdateWrapper<>();
            reopenWrapper.eq(Alert::getAlertId, alertId)
                    .set(Alert::getStatus, "active")
                    .set(Alert::getHandlerId, null)
                    .set(Alert::getResolvedAt, null)
                    .set(Alert::getAssignedAt, null)
                    .set(Alert::getResolveNote, null);
            alertMapper.update(null, reopenWrapper);

            if (targetUserId != null) {
                LambdaUpdateWrapper<SysUser> unfreezeWrapper = new LambdaUpdateWrapper<>();
                unfreezeWrapper.eq(SysUser::getUserId, targetUserId)
                        .set(SysUser::getStatus, "active")
                        .set(SysUser::getFrozenExpire, null);
                userMapper.update(null, unfreezeWrapper);
                log.info("Market block revoked | userId={} | alertId={} | handlerId={}",
                        targetUserId, alertId, handlerId);
            }
        } else {
            // 2. 更新预警状态
            alert.setStatus(newStatus);
            alert.setResolveNote(resolveDTO.getRemark());
            alert.setHandlerId(handlerId);
            if ("resolved".equals(newStatus)) {
                alert.setResolvedAt(new Date());
            }
            alertMapper.updateById(alert);
        }

        // 3. 如果需要清除软限制
        if (Boolean.TRUE.equals(resolveDTO.getClearSoftBan()) && targetUserId != null) {
            // 清除 Redis 限流计数器 Key
            tokenBlacklistUtils.clearUserRateLimitKeys(targetUserId);
            // 清除 Redis 软限制 Key
            tokenBlacklistUtils.clearSoftBan(targetUserId);
            log.info("Soft ban cleared | userId={} | alertId={} | handlerId={}",
                    targetUserId, alertId, handlerId);
        }

        // 4. 清除缓存
        redisTemplate.delete(ACTIVE_ALERTS_CACHE_KEY);

        // 5. 审计日志
        OperationLog logEntry = new OperationLog();
        logEntry.setOperatorId(handlerId);
        logEntry.setOperatorType("admin");
        logEntry.setAction("resolve_alert");
        logEntry.setTargetType("alert");
        logEntry.setTargetId(alertId);
        logEntry.setDetails("{\"newStatus\":\"" + newStatus + "\", \"remark\":\"" 
                + sanitizeJson(resolveDTO.getRemark()) + "\", \"clearSoftBan\":" + resolveDTO.getClearSoftBan() + "}");
        logEntry.setModule("market_monitor");
        logEntry.setResult("success");
        logEntry.setCreatedAt(LocalDateTime.now());
        operationLogMapper.insert(logEntry);

        log.info("ALERT RESOLVED | alertId={} | newStatus={} | handlerId={} | clearSoftBan={}",
                alertId, newStatus, handlerId, resolveDTO.getClearSoftBan());
    }

    // ============================================================
    //  接口四：获取预警详情（证据链展示）
    // ============================================================
    @Override
    public AlertVO getAlertDetail(Long alertId) {
        Alert alert = alertMapper.selectById(alertId);
        if (alert == null) {
            throw new RuntimeException("预警不存在，ID: " + alertId);
        }

        return toAlertVO(alert);
    }

    // ============================================================
    //  辅助方法
    // ============================================================

    /**
     * Alert 实体 → AlertVO
     */
    private AlertVO toAlertVO(Alert alert) {
        AlertVO vo = new AlertVO();
        vo.setAlertId(alert.getAlertId());
        vo.setLevel(alert.getLevel());
        vo.setSource(alert.getSource());
        vo.setMessage(alert.getMessage());
        vo.setStatus(alert.getStatus());
        vo.setServiceName(alert.getServiceName());
        vo.setHandlerId(alert.getHandlerId());
        vo.setHandlerName(alert.getHandlerName());
        vo.setTargetUserId(alert.getTargetUserId());
        vo.setTargetIp(alert.getTargetIp());
        vo.setTargetType(alert.getTargetType());
        vo.setRuleName(alert.getRuleName());
        vo.setEvidence(alert.getEvidence());
        vo.setAssignedAt(alert.getAssignedAt());
        vo.setCreatedAt(alert.getCreatedAt());
        vo.setResolvedAt(alert.getResolvedAt());
        vo.setResolveNote(alert.getResolveNote());
        
        // 设置处理人信息（如果有）
        if (alert.getHandlerId() != null) {
            SysUser handler = userMapper.selectById(alert.getHandlerId());
            if (handler != null) {
                vo.setHandlerName(handler.getUsername());
            }
        }
        
        return vo;
    }

    private List<Long> resolveTargetUsersFromAlerts(List<Long> alertIds) {
        if (alertIds == null || alertIds.isEmpty()) {
            return Collections.emptyList();
        }

        LambdaQueryWrapper<Alert> wrapper = new LambdaQueryWrapper<>();
        wrapper.in(Alert::getAlertId, alertIds)
                .isNotNull(Alert::getTargetUserId);

        return alertMapper.selectList(wrapper).stream()
                .map(Alert::getTargetUserId)
                .filter(Objects::nonNull)
                .distinct()
                .collect(Collectors.toList());
    }

    private Long queryLong(String sql, Long defaultValue) {
        try {
            Long value = jdbcTemplate.queryForObject(sql, Long.class);
            return value != null ? value : defaultValue;
        } catch (Exception e) {
            log.debug("Market statistics query failed: {}", sql, e);
            return defaultValue;
        }
    }

    private String queryString(String sql, String defaultValue) {
        try {
            String value = jdbcTemplate.queryForObject(sql, String.class);
            return value != null ? value : defaultValue;
        } catch (Exception e) {
            log.debug("Market statistics query failed: {}", sql, e);
            return defaultValue;
        }
    }

    private String sanitizeJson(String value) {
        if (value == null) {
            return "";
        }
        return value.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}
