package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 重新指派标注任务DTO
 */
@Data
@Schema(description = "重新指派标注任务参数")
public class ReassignTaskDTO {
    
    @NotNull(message = "任务ID不能为空")
    @Schema(description = "任务ID", example = "1")
    private Long taskId;
    
    @NotBlank(message = "指派对象不能为空")
    @Schema(description = "指派给谁（HR用户名或ID）", example = "hr_xiaowang")
    private String assignedTo;
    
    @Schema(description = "截止时间", example = "2026-06-10 18:00:00")
    private String deadline;
    
    @Schema(description = "备注说明", example = "原标注员请假，重新指派")
    private String remark;
}
