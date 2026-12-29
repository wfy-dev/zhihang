package gzu.org.zhihangmanager.config;

import gzu.org.zhihangmanager.domain.ServiceMetrics;
import gzu.org.zhihangmanager.mapper.ServiceMetricsMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.Date;
import java.util.UUID;

/**
 * 微服务指标采集定时任务
 * 定期采集各微服务的性能指标并存储到数据库
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class ServiceMetricsCollector {
    
    private final ServiceMetricsMapper serviceMetricsMapper;
    
    /**
     * 每5分钟采集一次微服务指标
     */
    @Scheduled(fixedRate = 300000) // 5分钟
    public void collectMetrics() {
        log.info("开始采集微服务指标...");
        
        try {
            // TODO: 实际项目中应该从监控平台(如Prometheus、Actuator)获取真实指标
            // 这里仅作为示例，生成模拟数据
            
            String[] services = {"user-service", "job-service", "company-service", 
                                "interview-service", "learning-service", "ai-agent-service"};
            
            for (String serviceName : services) {
                ServiceMetrics metrics = new ServiceMetrics();
                metrics.setServiceName(serviceName);
                metrics.setInstanceId(UUID.randomUUID().toString().substring(0, 8));
                
                // 模拟指标数据
                metrics.setCpuUsage(Math.random() * 100);
                metrics.setMemoryUsage(Math.random() * 100);
                metrics.setDiskUsage(Math.random() * 100);
                metrics.setQps(Math.random() * 1000);
                metrics.setAvgResponseTime(Math.random() * 500);
                metrics.setErrorRate(Math.random() * 5);
                metrics.setActiveConnections((int) (Math.random() * 500));
                metrics.setThreadPoolUsage(Math.random() * 100);
                
                // 根据错误率和响应时间判断健康状态
                if (metrics.getErrorRate() > 3 || metrics.getAvgResponseTime() > 1000) {
                    metrics.setHealthStatus("unhealthy");
                } else if (metrics.getErrorRate() > 1 || metrics.getAvgResponseTime() > 500) {
                    metrics.setHealthStatus("degraded");
                } else {
                    metrics.setHealthStatus("healthy");
                }
                
                metrics.setCollectedAt(new Date());
                metrics.setCreatedAt(new Date());
                
                serviceMetricsMapper.insert(metrics);
            }
            
            log.info("微服务指标采集完成");
            
            // 清理7天前的旧数据
            cleanExpiredMetrics();
            
        } catch (Exception e) {
            log.error("微服务指标采集失败", e);
        }
    }
    
    /**
     * 每天凌晨2点清理7天前的指标数据
     */
    @Scheduled(cron = "0 0 2 * * ?")
    public void cleanExpiredMetrics() {
        log.info("开始清理过期微服务指标...");
        
        try {
            // 计算7天前的日期
            java.util.Calendar calendar = java.util.Calendar.getInstance();
            calendar.add(java.util.Calendar.DAY_OF_YEAR, -7);
            Date beforeDate = calendar.getTime();
            
            int deletedCount = serviceMetricsMapper.deleteExpiredMetrics(beforeDate);
            
            log.info("清理过期微服务指标完成，删除记录数：{}", deletedCount);
        } catch (Exception e) {
            log.error("清理过期微服务指标失败", e);
        }
    }
}
