package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

/**
 * 微服务指标VO
 */
@Data
@Schema(description = "微服务性能指标")
public class ServiceMetricsVO {
    
    @Schema(description = "服务名称")
    private String serviceName;
    
    @Schema(description = "服务实例ID")
    private String instanceId;
    
    @Schema(description = "CPU使用率 (%)")
    private Double cpuUsage;
    
    @Schema(description = "内存使用率 (%)")
    private Double memoryUsage;
    
    @Schema(description = "磁盘使用率 (%)")
    private Double diskUsage;
    
    @Schema(description = "请求QPS (每秒查询数)")
    private Double qps;
    
    @Schema(description = "平均响应时间 (ms)")
    private Double avgResponseTime;
    
    @Schema(description = "错误率 (%)")
    private Double errorRate;
    
    @Schema(description = "活跃连接数")
    private Integer activeConnections;
    
    @Schema(description = "线程池使用率 (%)")
    private Double threadPoolUsage;
    
    @Schema(description = "健康状态 (healthy/degraded/unhealthy)")
    private String healthStatus;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "采集时间")
    private Date collectedAt;
}
