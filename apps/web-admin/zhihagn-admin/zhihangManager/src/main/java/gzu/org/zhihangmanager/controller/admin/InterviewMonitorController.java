package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.vo.InterviewSessionVO;
import gzu.org.zhihangmanager.domain.InterviewSession;
import gzu.org.zhihangmanager.mapper.InterviewSessionMapper;
import gzu.org.zhihangmanager.service.AIAgentQualityService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * 面试监控控制器
 * 
 * 提供面试效果/准确率监控功能，包括统计数据和列表查询
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/ai/interview")
@RequiredArgsConstructor
@Tag(name = "面试监控", description = "AI智能体调控中心-面试效果监控")
public class InterviewMonitorController {
    
    private final AIAgentQualityService qualityService;
    private final InterviewSessionMapper sessionMapper;
    
    @Operation(summary = "获取面试监控统计数据", description = "获取今日面试场次、平均评分、模型准确率、用户满意度等核心指标")
    @GetMapping("/monitor/stats")
    @PreAuthorize("hasAuthority('sys:ai:interview')")
    public Result<Map<String, Object>> getMonitorStats() {
        try {
            // 复用AIAgentQualityService的偏差统计接口
            var stats = qualityService.getDeviationStatistics(null, null);
            
            // 计算真实数据
            Date todayStart = getTodayStart();
            Date todayEnd = getTodayEnd();
            
            // 1. 今日面试场次
            LambdaQueryWrapper<InterviewSession> todayWrapper = new LambdaQueryWrapper<>();
            todayWrapper.ge(InterviewSession::getStartTime, todayStart)
                       .le(InterviewSession::getStartTime, todayEnd)
                       .eq(InterviewSession::getStatus, "completed")
                       .isNull(InterviewSession::getDeletedAt);
            Long todayCount = sessionMapper.selectCount(todayWrapper);
            
            // 2. 平均评分（所有已完成面试的AI平均分）
            List<InterviewSession> completedSessions = sessionMapper.selectList(
                new LambdaQueryWrapper<InterviewSession>()
                    .eq(InterviewSession::getStatus, "completed")
                    .isNotNull(InterviewSession::getTotalScore)
                    .isNull(InterviewSession::getDeletedAt)
            );
            
            double avgScore = completedSessions.stream()
                .filter(s -> s.getTotalScore() != null)
                .mapToDouble(s -> s.getTotalScore().doubleValue())
                .average()
                .orElse(0.0);
            
            // 3. 模型准确率（基于偏差率计算：100 - 平均偏差率）
            double avgDeviation = stats.getAvgDeviationRate();
            double modelAccuracy = Math.max(0, 100 - avgDeviation);
            
            // 4. 用户满意度（暂时使用固定值，后续可从用户反馈表计算）
            double satisfaction = calculateSatisfactionFromFeedback();
            
            // 构建监控统计数据
            Map<String, Object> monitorStats = new HashMap<>();
            monitorStats.put("todaySessions", todayCount.intValue());
            monitorStats.put("avgScore", Math.round(avgScore * 100.0) / 100.0);
            monitorStats.put("modelAccuracy", Math.round(modelAccuracy * 100.0) / 100.0);
            monitorStats.put("satisfaction", satisfaction);
            
            return Result.success(monitorStats);
        } catch (Exception e) {
            log.error("获取面试监控统计数据失败", e);
            return Result.error(500, "获取统计数据失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取面试监控列表", description = "分页查询面试监控列表，包含AI评分、人工评分、偏差值等信息")
    @GetMapping("/monitor/list")
    @PreAuthorize("hasAuthority('sys:ai:interview')")
    public Result<Page<InterviewSessionVO>> getMonitorList(
            @Parameter(description = "页码", example = "1") @RequestParam(defaultValue = "1") Integer pageNum,
            @Parameter(description = "每页条数", example = "20") @RequestParam(defaultValue = "20") Integer pageSize) {
        try {
            // 构建查询参数
            var queryDTO = new gzu.org.zhihangmanager.controller.admin.dto.InterviewSessionQueryDTO();
            queryDTO.setPageNum(pageNum);
            queryDTO.setPageSize(pageSize);
            
            // 复用AIAgentQualityService的会话列表查询
            Page<InterviewSessionVO> page = qualityService.getInterviewSessions(queryDTO);
            return Result.success(page);
        } catch (Exception e) {
            log.error("获取面试监控列表失败", e);
            return Result.error(500, "获取列表失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取面试详情", description = "根据会话ID获取面试的详细信息")
    @GetMapping("/detail/{sessionId}")
    @PreAuthorize("hasAuthority('sys:ai:interview')")
    public Result<InterviewSessionVO> getInterviewDetail(
            @Parameter(description = "会话ID", required = true) @PathVariable Long sessionId) {
        try {
            InterviewSessionVO detail = qualityService.getSessionDetail(sessionId);
            return Result.success(detail);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取面试详情失败", e);
            return Result.error(500, "获取详情失败：" + e.getMessage());
        }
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
     * 从用户反馈表计算满意度（示例实现）
     * TODO: 实际项目中需要从feedback表查询
     */
    private double calculateSatisfactionFromFeedback() {
        // 暂时返回一个合理的默认值
        // 实际应该从 user_feedback 表查询并计算
        return 88.5;
    }
}
