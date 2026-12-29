package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 告警解决请求 DTO
 */
@Data
@Schema(description = "告警解决请求参数")
public class AlertResolveDTO {

    @NotNull(message = "告警ID不能为空")
    @Schema(description = "告警ID", required = true, example = "1")
    private Long alertId;

    @Schema(description = "目标状态：acknowledged-已确认忽略, resolved-已解决", example = "resolved")
    private String status;

    @Schema(description = "是否清除软限制（Redis限流计数器与黑名单）", example = "true")
    private Boolean clearSoftBan;

    @Schema(description = "关联用户ID（清除软限制时需要）", example = "1001")
    private Long userId;

    @NotBlank(message = "处理备注不能为空")
    @Schema(description = "处理备注", required = true, example = "已排查问题并修复")
    private String remark;
}
