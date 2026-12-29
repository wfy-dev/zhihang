package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 告警聚合实体
 */
@Data
@TableName("alert_aggregation")
@Schema(description = "告警聚合")
public class AlertAggregation {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "聚合ID")
    private Long aggregationId;
    
    @Schema(description = "规则ID")
    private Long ruleId;
    
    @Schema(description = "聚合键")
    private String alertKey;
    
    @Schema(description = "告警次数")
    private Integer alertCount;
    
    @Schema(description = "首次告警时间")
    private LocalDateTime firstAlertTime;
    
    @Schema(description = "最后告警时间")
    private LocalDateTime lastAlertTime;
    
    @Schema(description = "样本告警ID")
    private Long sampleAlertId;
    
    @Schema(description = "状态：active/resolved")
    private String status;
    
    @Schema(description = "解决时间")
    private LocalDateTime resolvedAt;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
