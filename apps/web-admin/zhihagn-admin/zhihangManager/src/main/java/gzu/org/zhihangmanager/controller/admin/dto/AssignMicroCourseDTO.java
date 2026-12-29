package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量分配微课 DTO
 */
@Data
@Schema(description = "批量分配参数")
public class AssignMicroCourseDTO {

    @NotEmpty(message = "资源ID列表不能为空")
    @Schema(description = "要分配的微课资源ID列表", required = true)
    private List<Long> resourceIds;

    @NotEmpty(message = "学生群体ID列表不能为空")
    @Schema(description = "目标学生群体ID列表", required = true)
    private List<Long> groupIds;

    @Future(message = "截止时间必须是未来时间")
    @Schema(description = "任务截止时间", required = true, example = "2026-06-30")
    private String deadline;
}
