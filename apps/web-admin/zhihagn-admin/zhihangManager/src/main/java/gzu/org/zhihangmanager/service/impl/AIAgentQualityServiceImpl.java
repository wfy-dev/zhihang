package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.AssignAnnotationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.InterviewSessionQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.DeviationStatsVO;
import gzu.org.zhihangmanager.controller.admin.vo.InterviewSessionVO;
import gzu.org.zhihangmanager.domain.*;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.AIAgentQualityService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.math.BigDecimal;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;

/**
 * AI智能体质量监控服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class AIAgentQualityServiceImpl implements AIAgentQualityService {
    
    private final InterviewSessionMapper sessionMapper;
    private final AnnotationMapper annotationMapper;
    private final SysUserMapper userMapper;
    private final HrProfileMapper hrProfileMapper;
    private final OperationLogMapper operationLogMapper;
    
    @Override
    public DeviationStatsVO getDeviationStatistics(String startTime, String endTime) {
        log.info("获取人机评分偏差统计，时间范围：{} - {}", startTime, endTime);
        
        DeviationStatsVO stats = new DeviationStatsVO();
        
        // 1. 计算今日面试场次
        Date todayStart = getTodayStart();
        Date todayEnd = getTodayEnd();
        
        LambdaQueryWrapper<InterviewSession> todayWrapper = new LambdaQueryWrapper<>();
        todayWrapper.ge(InterviewSession::getStartTime, todayStart)
                   .le(InterviewSession::getStartTime, todayEnd)
                   .eq(InterviewSession::getStatus, "completed")
                   .isNull(InterviewSession::getDeletedAt);
        Long todayCount = sessionMapper.selectCount(todayWrapper);
        stats.setTodaySessionCount(todayCount.intValue());
        
        // 2. 查询所有已完成的面试会话（用于计算偏差）
        Page<InterviewSessionVO> page = new Page<>(1, 1000); // 取大量数据用于统计
        Page<InterviewSessionVO> sessionsPage = sessionMapper.selectSessionsWithScores(
            page,
            parseDate(startTime),
            parseDate(endTime),
            null
        );
        
        List<InterviewSessionVO> sessions = sessionsPage.getRecords();
        
        if (!sessions.isEmpty()) {
            // 3. 计算平均偏差率、最大偏差、最小偏差
            double totalDeviation = 0;
            double maxDev = 0;
            double minDev = Double.MAX_VALUE;
            int validCount = 0;
            
            for (InterviewSessionVO session : sessions) {
                if (session.getHrScore() != null && session.getAiScore() != null) {
                    double deviation = Math.abs(session.getAiScore().doubleValue() - session.getHrScore().doubleValue());
                    totalDeviation += deviation;
                    maxDev = Math.max(maxDev, deviation);
                    minDev = Math.min(minDev, deviation);
                    validCount++;
                }
            }
            
            if (validCount > 0) {
                stats.setAvgDeviationRate(Math.round(totalDeviation / validCount * 100.0) / 100.0);
                stats.setMaxDeviation(Math.round(maxDev * 100.0) / 100.0);
                stats.setMinDeviation(Math.round(minDev * 100.0) / 100.0);
            } else {
                stats.setAvgDeviationRate(0.0);
                stats.setMaxDeviation(0.0);
                stats.setMinDeviation(0.0);
            }
            
            // 4. 统计待标注和已标注数量
            long pendingCount = sessions.stream()
                .filter(s -> "pending".equals(s.getAnnotationStatus()))
                .count();
            long completedCount = sessions.stream()
                .filter(s -> "completed".equals(s.getAnnotationStatus()))
                .count();
            
            stats.setPendingAnnotationCount((int) pendingCount);
            stats.setCompletedAnnotationCount((int) completedCount);
        } else {
            stats.setAvgDeviationRate(0.0);
            stats.setMaxDeviation(0.0);
            stats.setMinDeviation(0.0);
            stats.setPendingAnnotationCount(0);
            stats.setCompletedAnnotationCount(0);
        }
        
        log.info("偏差统计完成：今日场次={}, 平均偏差={}%, 待标注={}, 已标注={}", 
                 stats.getTodaySessionCount(), stats.getAvgDeviationRate(),
                 stats.getPendingAnnotationCount(), stats.getCompletedAnnotationCount());
        
        return stats;
    }
    
    @Override
    public Page<InterviewSessionVO> getInterviewSessions(InterviewSessionQueryDTO queryDTO) {
        log.info("查询面试会话列表，参数：{}", queryDTO);
        
        // 构建分页对象
        Page<InterviewSessionVO> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        
        // 执行查询
        Page<InterviewSessionVO> resultPage = sessionMapper.selectSessionsWithScores(
            page,
            parseDate(queryDTO.getStartTime()),
            parseDate(queryDTO.getEndTime()),
            queryDTO.getAnnotationStatus()
        );
        
        log.info("查询完成，共{}条记录", resultPage.getTotal());
        return resultPage;
    }
    
    @Override
    public InterviewSessionVO getSessionDetail(Long sessionId) {
        log.info("获取面试会话详情，ID：{}", sessionId);
        
        InterviewSessionVO detail = sessionMapper.getSessionDetail(sessionId);
        if (detail == null) {
            throw new IllegalArgumentException("面试会话不存在，ID：" + sessionId);
        }
        
        log.info("获取详情成功");
        return detail;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void assignAnnotationTask(AssignAnnotationDTO dto, Long operatorId) {
        log.info("开始指派标注任务，会话ID：{}，HR ID：{}，操作人ID：{}", 
                 dto.getSessionId(), dto.getHrId(), operatorId);
        
        // 1. 校验面试会话是否存在
        InterviewSession session = sessionMapper.selectById(dto.getSessionId());
        if (session == null) {
            throw new IllegalArgumentException("面试会话不存在，ID：" + dto.getSessionId());
        }
        
        // 2. 校验HR是否存在
        SysUser hrUser = userMapper.selectById(dto.getHrId());
        if (hrUser == null) {
            throw new IllegalArgumentException("HR用户不存在，ID：" + dto.getHrId());
        }
        
        // 3. 验证该用户是否为HR
        LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
        hrWrapper.eq(HrProfile::getUserId, dto.getHrId());
        HrProfile hrProfile = hrProfileMapper.selectOne(hrWrapper);
        if (hrProfile == null) {
            throw new IllegalArgumentException("该用户不是HR，无法指派标注任务");
        }
        
        // 4. 查找该会话的所有问答记录，并为每个问答创建标注任务
        // 注意：这里假设存在qa_records表，如果不存在需要调整逻辑
        // 暂时简化为记录操作日志
        
        // 5. 审计留痕 - 写入operation_logs
        String detailsJson = String.format(
            "{\"sessionId\":%d,\"hrId\":%d,\"hrName\":\"%s\",\"instruction\":\"%s\"}",
            dto.getSessionId(),
            dto.getHrId(),
            escapeJsonString(hrUser.getUsername()),
            escapeJsonString(dto.getInstruction())
        );
        
        OperationLog operationLog = new OperationLog();
        operationLog.setOperatorId(operatorId);
        operationLog.setOperatorType("admin");
        operationLog.setAction("assign_annotation_task");
        operationLog.setTargetType("interview_session");
        operationLog.setTargetId(dto.getSessionId());
        operationLog.setDetails(detailsJson);
        operationLogMapper.insert(operationLog);
        
        log.info("标注任务指派成功，操作ID={}", operationLog.getLogId());
        
        // TODO: 实际项目中需要在这里向HR发送站内通知
        // UserNotification notification = new UserNotification();
        // notification.setUserId(dto.getHrId());
        // notification.setTitle("新的标注任务");
        // notification.setContent("您有一个新的面试问答标注任务，请及时处理。");
        // ...
    }
    
    /**
     * 获取今日开始时间
     */
    private Date getTodayStart() {
        try {
            SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd 00:00:00");
            return sdf.parse(sdf.format(new Date()));
        } catch (Exception e) {
            log.error("解析今日开始时间失败", e);
            return new Date();
        }
    }
    
    /**
     * 获取今日结束时间
     */
    private Date getTodayEnd() {
        try {
            SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd 23:59:59");
            return sdf.parse(sdf.format(new Date()));
        } catch (Exception e) {
            log.error("解析今日结束时间失败", e);
            return new Date();
        }
    }
    
    /**
     * 解析日期字符串
     */
    private Date parseDate(String dateStr) {
        if (!StringUtils.hasText(dateStr)) {
            return null;
        }
        try {
            SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
            return sdf.parse(dateStr);
        } catch (Exception e) {
            log.warn("日期解析失败：{}", dateStr);
            return null;
        }
    }
    
    /**
     * 转义JSON字符串中的特殊字符
     */
    private String escapeJsonString(String input) {
        if (input == null) {
            return "";
        }
        return input.replace("\\", "\\\\")
                    .replace("\"", "\\\"")
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t");
    }
}
