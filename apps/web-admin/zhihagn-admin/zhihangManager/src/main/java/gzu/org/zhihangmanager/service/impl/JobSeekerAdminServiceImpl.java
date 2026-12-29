package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.databind.ObjectMapper;
import gzu.org.zhihangmanager.annotation.OperationLogAnnotation;
import gzu.org.zhihangmanager.controller.admin.dto.AccountStatusDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.*;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.JobSeekerAdminService;
import org.springframework.beans.BeanUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class JobSeekerAdminServiceImpl implements JobSeekerAdminService {

    @Autowired
    private SysUserMapper userMapper;
    
    @Autowired
    private JobSeekerProfileMapper seekerProfileMapper;
    
    @Autowired
    private ResumeMapper resumeMapper;
    
    @Autowired
    private AbilityRadarMapper abilityRadarMapper;
    
    @Autowired
    private UserBehaviorLogMapper behaviorLogMapper;
    
    @Autowired
    private AlertMapper alertMapper;
    
    @Autowired
    private OperationLogMapper operationLogMapper;

    @Override
    public Page<SysUser> getJobSeekerPage(JobSeekerQueryDTO queryDTO) {
        Page<SysUser> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        Page<SysUser> resultPage = userMapper.selectJobSeekerPage(page, queryDTO);
        
        // 如果有活跃度筛选，在内存中过滤
        if (queryDTO.getActivityLevel() != null && !queryDTO.getActivityLevel().isEmpty()) {
            List<SysUser> filteredUsers = resultPage.getRecords().stream()
                .filter(user -> {
                    String activityLevel = getUserActivityLevel(user.getUserId());
                    return queryDTO.getActivityLevel().equals(activityLevel);
                })
                .collect(Collectors.toList());
            
            // 创建新的分页结果
            Page<SysUser> filteredPage = new Page<>(resultPage.getCurrent(), resultPage.getSize(), resultPage.getTotal());
            filteredPage.setRecords(filteredUsers);
            return filteredPage;
        }
        
        // 如果有最低行为次数阈值筛选，使用批量查询优化性能
        if (queryDTO.getMinBehaviorCount() != null && queryDTO.getMinBehaviorCount() > 0) {
            List<Long> userIds = resultPage.getRecords().stream()
                .map(SysUser::getUserId)
                .collect(Collectors.toList());
            
            if (!userIds.isEmpty()) {
                int days = queryDTO.getActivityDays() != null ? queryDTO.getActivityDays() : 14;
                Map<Long, Integer> behaviorCountMap = behaviorLogMapper.batchCountByUserIdsAndDays(userIds, days);
                
                List<SysUser> filteredUsers = resultPage.getRecords().stream()
                    .filter(user -> {
                        Integer count = behaviorCountMap.getOrDefault(user.getUserId(), 0);
                        return count >= queryDTO.getMinBehaviorCount();
                    })
                    .collect(Collectors.toList());
                
                Page<SysUser> filteredPage = new Page<>(resultPage.getCurrent(), resultPage.getSize(), resultPage.getTotal());
                filteredPage.setRecords(filteredUsers);
                return filteredPage;
            }
        }
        
        return resultPage;
    }

    @Override
    public JobSeekerDetailVO getJobSeekerDetail(Long userId) {
        // 1. 获取账号基础信息
        SysUser user = userMapper.selectById(userId);
        if (user == null || !"job_seeker".equals(user.getRoleType())) {
            throw new RuntimeException("求职者用户不存在");
        }

        // 2. 获取用户扩展画像主体
        JobSeekerProfile profile = seekerProfileMapper.selectOne(
                new LambdaQueryWrapper<JobSeekerProfile>().eq(JobSeekerProfile::getUserId, userId));

        // 3. 构建统一返回对象
        JobSeekerDetailVO detailVO = new JobSeekerDetailVO();
        BeanUtils.copyProperties(user, detailVO);

        if (profile != null) {
            detailVO.setRealName(profile.getRealName());
            detailVO.setGender(profile.getGender());
            detailVO.setSchool(profile.getSchool());
            detailVO.setEducation(profile.getEducation());
            detailVO.setDesiredCity(profile.getDesiredCity());
        }

        // 4. 读取简历结构化解析快照 (获取最新的一份)
        Resume resume = resumeMapper.selectOne(new LambdaQueryWrapper<Resume>()
                .eq(Resume::getUserId, userId)
                .orderByDesc(Resume::getCreatedAt)
                .last("LIMIT 1"));
        if (resume != null) {
            detailVO.setResumeParsedJson(resume.getParsedData());
        }

        // 5. 读取最新的五维能力雷达分快照
        AbilityRadar radar = abilityRadarMapper.selectOne(new LambdaQueryWrapper<AbilityRadar>()
                .eq(AbilityRadar::getUserId, userId)
                .orderByDesc(AbilityRadar::getSnapshotTime)
                .last("LIMIT 1"));
        if (radar != null) {
            detailVO.setAbilityRadarJson(radar);
        }

        return detailVO;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(
            action = "#statusDTO.status.equals('frozen') ? 'freeze_user' : (#statusDTO.status.equals('active') ? 'unfreeze_user' : 'ban_account')",
            module = "seeker",
            sensitive = true,
            targetType = "user",
            targetId = "#statusDTO.userId"
    )
    public void changeAccountStatus(AccountStatusDTO statusDTO) {
        SysUser user = userMapper.selectById(statusDTO.getUserId());
        if (user == null) {
            throw new RuntimeException("该求职者账号不存在");
        }

        String oldStatus = user.getStatus();
        String targetStatus = statusDTO.getStatus();
        user.setStatus(targetStatus);

        // 如果是执行“冻结”操作，动态计算到期解封时间
        if ("frozen".equals(targetStatus) && statusDTO.getFreezeDays() != null) {
            Calendar calendar = Calendar.getInstance();
            calendar.setTime(new Date());
            calendar.add(Calendar.DAY_OF_MONTH, statusDTO.getFreezeDays());
            user.setFrozenExpire(calendar.getTime());
        } else {
            // 如果是执行“解封(active)”或“注销(banned)”，清空到期时间
            user.setFrozenExpire(null);
        }

        userMapper.updateById(user);
        
        // 记录操作日志（假设操作员ID为1，实际应从SecurityContext中获取）
        logOperation(1L, "admin", 
            "freeze_account".equals(targetStatus) ? "freeze_account" : 
            "unfreeze_account".equals(targetStatus) ? "unfreeze_account" : "ban_account",
            "user", statusDTO.getUserId(),
            Map.of("oldStatus", oldStatus, "newStatus", targetStatus, "freezeDays", statusDTO.getFreezeDays()),
            "127.0.0.1");
        
        // 检测异常行为
        detectAbnormalBehavior(statusDTO.getUserId());
    }

    @Override
    public List<UserBehaviorLog> getUserBehaviorLogs(Long userId) {
        return behaviorLogMapper.selectByUserId(userId);
    }

    @Override
    public String getUserActivityLevel(Long userId) {
        // 统计最近7天的行为次数
        Integer behaviorCount = behaviorLogMapper.countByUserIdAndDays(userId, 7);
        
        if (behaviorCount == null || behaviorCount == 0) {
            return "low";
        } else if (behaviorCount < 10) {
            return "medium";
        } else {
            return "high";
        }
    }

    @Override
    public void logOperation(Long operatorId, String operatorType, String action, String targetType, Long targetId, Object details, String ipAddress) {
        OperationLog log = new OperationLog();
        log.setOperatorId(operatorId);
        log.setOperatorType(operatorType);
        log.setAction(action);
        log.setTargetType(targetType);
        log.setTargetId(targetId);
        try {
            log.setDetails(details instanceof String ? (String) details : new ObjectMapper().writeValueAsString(details));
        } catch (Exception e) {
            log.setDetails(String.valueOf(details));
        }
        log.setIpAddress(ipAddress);
        operationLogMapper.insert(log);
    }

    @Override
    public void createAlert(String level, String source, String message) {
        Alert alert = new Alert();
        alert.setLevel(level);
        alert.setSource(source);
        alert.setMessage(message);
        alert.setStatus("active");
        alertMapper.insert(alert);
    }

    @Override
    public List<Alert> getActiveAlerts() {
        return alertMapper.selectActiveAlerts();
    }

    @Override
    public List<OperationLog> getUserOperationLogs(Long userId) {
        return operationLogMapper.selectByTargetId("user", userId);
    }

    @Override
    public void detectAbnormalBehavior(Long userId) {
        // 1. 检测短时间内的频繁操作（例如：1小时内超过50次行为）
        Integer recentCount = behaviorLogMapper.countByUserIdAndDays(userId, 1); // 最近1天
        if (recentCount != null && recentCount > 50) {
            createAlert("high", "behavior_monitor", 
                String.format("用户ID %d 在24小时内有 %d 次行为，疑似异常操作", userId, recentCount));
        }
        
        // 2. 检测账号状态变更后的异常
        SysUser user = userMapper.selectById(userId);
        if (user != null && "frozen".equals(user.getStatus())) {
            // 冻结账号仍有行为记录，生成预警
            Integer frozenCount = behaviorLogMapper.countByUserIdAndDays(userId, 7);
            if (frozenCount != null && frozenCount > 0) {
                createAlert("critical", "system_check", 
                    String.format("冻结账号(ID: %d)在最近7天内仍有 %d 次行为记录", userId, frozenCount));
            }
        }
        
        // 3. 检测非正常时间段的高频操作（可根据业务需求调整）
        // 这里仅作示例，实际应该查询具体时间段的行为
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public int autoUnfreezeExpiredAccounts() {
        // 查询所有冻结到期且未解封的账号
        List<SysUser> expiredUsers = userMapper.selectList(
            new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getStatus, "frozen")
                .le(SysUser::getFrozenExpire, new Date())
        );
        
        if (expiredUsers == null || expiredUsers.isEmpty()) {
            return 0;
        }
        
        int count = 0;
        for (SysUser user : expiredUsers) {
            String oldStatus = user.getStatus();
            user.setStatus("active");
            user.setFrozenExpire(null);
            userMapper.updateById(user);
            
            // 记录自动解封日志
            logOperation(0L, "system", "auto_unfreeze_account", 
                "user", user.getUserId(),
                Map.of("oldStatus", oldStatus, "newStatus", "active", "reason", "冻结到期自动解封"),
                "system");
            
            count++;
        }
        
        return count;
    }

    @Override
    public List<BehaviorTimelineVO> getBehaviorTimeline(Long userId) {
        return behaviorLogMapper.selectBehaviorTimeline(userId);
    }
}
