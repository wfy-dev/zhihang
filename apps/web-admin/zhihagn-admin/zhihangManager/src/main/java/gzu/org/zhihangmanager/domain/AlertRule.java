package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 预警规则配置实体
 */
@Data
@TableName("alert_rules")
@Schema(description = "预警规则配置")
public class AlertRule {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "规则ID")
    private Long ruleId;
    
    @Schema(description = "规则名称")
    private String ruleName;
    
    @Schema(description = "规则类型：behavior_monitor/service_monitor/security_monitor")
    private String ruleType;
    
    @Schema(description = "监控目标类型：user/company/job/system")
    private String targetType;
    
    @Schema(description = "条件表达式（JSON格式）")
    private String conditionExpression;
    
    @Schema(description = "告警级别：P0/P1/P2/P3")
    private String alertLevel;
    
    @Schema(description = "告警消息模板")
    private String alertMessageTemplate;
    
    @Schema(description = "是否启用")
    private Boolean isActive;
    
    @Schema(description = "冷却时间（秒）")
    private Integer cooldownSeconds;
    
    @Schema(description = "规则描述")
    private String description;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
