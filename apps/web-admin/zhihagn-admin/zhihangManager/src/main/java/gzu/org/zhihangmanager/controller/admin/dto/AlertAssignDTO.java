package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 告警指派DTO
 */
@Data
@Schema(description = "告警指派参数")
public class AlertAssignDTO {
    
    @NotNull(message = "告警ID不能为空")
    @Schema(description = "告警ID", required = true)
    private Long alertId;
    
    @NotNull(message = "处理人ID不能为空")
    @Schema(description = "处理人ID", required = true)
    private Long handlerId;
}
