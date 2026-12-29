package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量处理告警DTO
 */
@Data
@Schema(description = "批量处理告警参数")
public class BatchProcessAlertsDTO {
    
    @NotEmpty(message = "告警ID列表不能为空")
    @Schema(description = "告警ID列表", required = true)
    private List<Long> alertIds;
    
    @NotBlank(message = "操作类型不能为空")
    @Schema(description = "操作类型(acknowledge:确认/resolve:解决)", required = true)
    private String action;
    
    @NotBlank(message = "处理备注不能为空")
    @Schema(description = "处理备注", required = true)
    private String resolveNote;
}
