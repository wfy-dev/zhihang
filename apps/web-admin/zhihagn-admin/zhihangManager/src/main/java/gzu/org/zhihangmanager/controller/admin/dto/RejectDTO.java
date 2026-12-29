package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/**
 * 拒绝面经 DTO
 */
@Data
@Schema(description = "拒绝参数")
public class RejectDTO {

    @NotBlank(message = "拒绝原因不能为空")
    @Schema(description = "拒绝原因", required = true)
    private String reason;
}
