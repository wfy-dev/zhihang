package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

/**
 * 微服务性能指标实体
 * 用于监控各微服务的负载状态
 */
@Data
@TableName("service_metrics")
@Schema(description = "微服务性能指标")
public class ServiceMetrics {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "指标ID")
    private Long metricsId;
    
    @Schema(description = "服务名称 (如: user-service, job-service)")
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
    
    @Schema(description = "采集时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date collectedAt;
    
    @Schema(description = "创建时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createdAt;
}
