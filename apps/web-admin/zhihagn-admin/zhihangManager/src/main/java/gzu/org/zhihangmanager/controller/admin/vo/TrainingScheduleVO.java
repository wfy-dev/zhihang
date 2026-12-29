package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 模型训练调度配置VO
 */
@Data
@Schema(description = "模型训练调度配置视图对象")
public class TrainingScheduleVO {
    
    @Schema(description = "调度ID")
    private Long scheduleId;
    
    @Schema(description = "模型名称")
    private String modelName;
    
    @Schema(description = "Cron表达式")
    private String cronExpression;
    
    @Schema(description = "Cron表达式描述")
    private String cronDescription;
    
    @Schema(description = "是否启用")
    private Boolean isActive;
    
    @Schema(description = "上次执行时间")
    private LocalDateTime lastRunTime;
    
    @Schema(description = "下次执行时间")
    private LocalDateTime nextRunTime;
    
    @Schema(description = "调度描述")
    private String description;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
