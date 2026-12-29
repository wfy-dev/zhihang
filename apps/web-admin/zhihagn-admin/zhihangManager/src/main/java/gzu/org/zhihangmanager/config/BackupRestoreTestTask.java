package gzu.org.zhihangmanager.config;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import gzu.org.zhihangmanager.domain.BackupTestSchedule;
import gzu.org.zhihangmanager.mapper.BackupTestScheduleMapper;
import gzu.org.zhihangmanager.service.BackupRestoreTestService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;

import java.time.LocalDateTime;
import java.util.List;

/**
 * 备份恢复测试定时任务
 * 定期自动执行恢复测试并生成测试报告
 */
@Slf4j
@Configuration
@EnableScheduling
public class BackupRestoreTestTask {
    
    @Autowired
    private BackupTestScheduleMapper scheduleMapper;
    
    @Autowired
    private BackupRestoreTestService backupRestoreTestService;
    
    /**
     * 每分钟检查是否有需要执行的调度任务
     */
    @Scheduled(cron = "0 * * * * ?")
    public void checkScheduledTests() {
        log.info("========== 开始检查备份恢复测试调度 ==========");
        
        try {
            // 查询所有启用的调度配置
            LambdaQueryWrapper<BackupTestSchedule> wrapper = new LambdaQueryWrapper<>();
            wrapper.eq(BackupTestSchedule::getIsActive, true)
                   .orderByAsc(BackupTestSchedule::getScheduleId);
            
            List<BackupTestSchedule> schedules = scheduleMapper.selectList(wrapper);
            log.info("找到 {} 条启用的调度配置", schedules.size());
            
            LocalDateTime now = LocalDateTime.now();
            int executedCount = 0;
            
            for (BackupTestSchedule schedule : schedules) {
                try {
                    // 检查是否到达执行时间
                    if (schedule.getNextRunTime() != null && 
                        !now.isBefore(schedule.getNextRunTime())) {
                        
                        log.info("执行定时恢复测试，scheduleId: {}, scheduleName: {}", 
                                schedule.getScheduleId(), schedule.getScheduleName());
                        
                        // 执行测试
                        backupRestoreTestService.executeScheduledTest(schedule.getScheduleId());
                        executedCount++;
                        
                        // 计算下次执行时间（简化处理，实际应解析Cron表达式）
                        LocalDateTime nextRunTime = calculateNextRunTime(schedule.getCronExpression());
                        schedule.setNextRunTime(nextRunTime);
                        scheduleMapper.updateById(schedule);
                        
                        log.info("下次执行时间: {}", nextRunTime);
                    }
                } catch (Exception e) {
                    log.error("执行调度任务失败，scheduleId: {}", schedule.getScheduleId(), e);
                }
            }
            
            log.info("========== 备份恢复测试调度检查完成，执行测试数: {} ==========", executedCount);
        } catch (Exception e) {
            log.error("备份恢复测试调度检查失败", e);
        }
    }
    
    /**
     * 每天凌晨1点执行一次全量健康检查
     */
    @Scheduled(cron = "0 0 1 * * ?")
    public void dailyHealthCheck() {
        log.info("========== 执行每日备份系统健康检查 ==========");
        
        try {
            // 统计昨天的测试结果
            LocalDateTime yesterdayStart = LocalDateTime.now().minusDays(1).withHour(0).withMinute(0).withSecond(0);
            LocalDateTime yesterdayEnd = LocalDateTime.now().withHour(0).withMinute(0).withSecond(0);
            
            log.info("健康检查时间段: {} 至 {}", yesterdayStart, yesterdayEnd);
            
            // TODO: 发送健康检查报告给管理员
            // 可以集成邮件服务或站内信
            
            log.info("========== 每日备份系统健康检查完成 ==========");
        } catch (Exception e) {
            log.error("每日备份系统健康检查失败", e);
        }
    }
    
    /**
     * 根据Cron表达式计算下次执行时间
     * 简化版本：仅支持简单的cron表达式
     */
    private LocalDateTime calculateNextRunTime(String cronExpression) {
        // TODO: 实际项目中应使用专业的Cron解析库（如spring-cron-utils）
        // 这里仅作示例，假设是每天固定时间执行
        
        String[] parts = cronExpression.split(" ");
        if (parts.length >= 6) {
            int second = Integer.parseInt(parts[0]);
            int minute = Integer.parseInt(parts[1]);
            int hour = Integer.parseInt(parts[2]);
            
            LocalDateTime next = LocalDateTime.now()
                    .withHour(hour)
                    .withMinute(minute)
                    .withSecond(second)
                    .withNano(0)
                    .plusDays(1);
            
            return next;
        }
        
        // 默认返回明天同一时间
        return LocalDateTime.now().plusDays(1);
    }
}
