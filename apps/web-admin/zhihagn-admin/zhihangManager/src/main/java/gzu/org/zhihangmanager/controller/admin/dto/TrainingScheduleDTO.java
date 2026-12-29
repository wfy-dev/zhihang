package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/**
 * 模型训练调度配置DTO
 */
@Data
@Schema(description = "模型训练调度配置参数")
public class TrainingScheduleDTO {
    
    @Schema(description = "调度ID（更新时必填）")
    private Long scheduleId;
    
    @NotBlank(message = "模型名称不能为空")
    @Schema(description = "模型名称", example = "面试评估模型", requiredMode = Schema.RequiredMode.REQUIRED)
    private String modelName;
    
    @NotBlank(message = "Cron表达式不能为空")
    @Schema(description = "Cron表达式", example = "0 0 2 * * 1", requiredMode = Schema.RequiredMode.REQUIRED)
    private String cronExpression;
    
    @Schema(description = "是否启用", example = "true")
    private Boolean isActive;
    
    @Schema(description = "训练参数配置（JSON格式）")
    private String trainingParams;
    
    @Schema(description = "调度描述", example = "每周一凌晨2点自动训练")
    private String description;
}
