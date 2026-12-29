package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/**
 * 模型训练触发DTO
 */
@Data
@Schema(description = "模型训练触发参数")
public class TrainingTriggerDTO {
    
    @NotBlank(message = "模型名称不能为空")
    @Schema(description = "模型名称", example = "面试评估模型", requiredMode = Schema.RequiredMode.REQUIRED)
    private String modelName;
    
    @Schema(description = "训练参数配置（JSON格式）", example = "{\"epochs\": 10, \"batchSize\": 32}")
    private String trainingParams;
    
    @Schema(description = "操作说明", example = "手动触发模型重新训练")
    private String description;
}
