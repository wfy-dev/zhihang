package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 灰度流量调整DTO
 */
@Data
@Schema(description = "灰度流量调整请求")
public class GrayRatioAdjustDTO {
    
    @NotNull(message = "模型ID不能为空")
    @Schema(description = "模型ID")
    private Integer modelId;
    
    @NotNull(message = "灰度比例不能为空")
    @Min(value = 0, message = "灰度比例不能小于0")
    @Max(value = 100, message = "灰度比例不能大于100")
    @Schema(description = "灰度流量比例（0-100）")
    private Integer grayRatio;
}
