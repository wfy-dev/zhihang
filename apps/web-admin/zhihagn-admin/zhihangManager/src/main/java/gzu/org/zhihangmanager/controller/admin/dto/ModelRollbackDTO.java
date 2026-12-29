package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 模型回滚DTO
 */
@Data
@Schema(description = "模型回滚请求")
public class ModelRollbackDTO {
    
    @NotNull(message = "模型ID不能为空")
    @Schema(description = "需要回滚的模型ID")
    private Integer modelId;
    
    @Schema(description = "目标稳定版本ID（不传则自动选择上一个稳定版本）")
    private Integer targetStableModelId;
}
