package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

import java.util.List;

/**
 * 创建标注任务DTO
 */
@Data
@Schema(description = "创建标注任务参数")
public class CreateTaskDTO {
    
    @NotBlank(message = "任务名称不能为空")
    @Schema(description = "任务名称", example = "AI面试标注任务-20260604")
    private String taskName;
    
    @NotBlank(message = "指派对象不能为空")
    @Schema(description = "指派给谁（HR用户名或ID）", example = "hr_xiaowang")
    private String assignedTo;
    
    @NotBlank(message = "截止时间不能为空")
    @Schema(description = "截止时间", example = "2026-06-10 18:00:00")
    private String deadline;
    
    @Schema(description = "任务描述", example = "对昨日AI面试结果进行标注")
    private String description;
    
    @Schema(description = "关联的会话ID列表")
    private List<Long> sessionIds;
}
