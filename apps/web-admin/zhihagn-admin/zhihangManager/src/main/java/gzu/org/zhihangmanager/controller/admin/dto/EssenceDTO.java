package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 精华置顶设置 DTO
 */
@Data
@Schema(description = "精华置顶参数")
public class EssenceDTO {

    @NotNull(message = "置顶时长不能为空")
    @Schema(description = "置顶时长（天）", required = true, example = "7")
    private Integer duration;

    @Schema(description = "推荐语", example = "优质面经，值得参考")
    private String recommendReason;
}
