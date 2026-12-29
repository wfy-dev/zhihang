package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 指派标注任务DTO
 */
@Data
@Schema(description = "指派标注任务参数")
public class AssignAnnotationDTO {
    
    @NotNull(message = "会话ID不能为空")
    @Schema(description = "面试会话ID", required = true, example = "12345")
    private Long sessionId;
    
    @NotNull(message = "HR ID不能为空")
    @Schema(description = "HR用户ID", required = true, example = "67890")
    private Long hrId;
    
    @NotBlank(message = "标注说明不能为空")
    @Schema(description = "标注说明", required = true, example = "请对该候选人的技术能力进行详细标注，重点关注算法设计和问题解决能力。")
    private String instruction;
}
