package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
@Schema(description = "岗位审核驳回请求体")
public class JobRejectDTO {

    @NotBlank(message = "驳回原因不能为空")
    @Schema(description = "驳回或要求修改的原因", required = true, example = "岗位描述不清晰，请详细说明工作内容。")
    private String reason;
}
