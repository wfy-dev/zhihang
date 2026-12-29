package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Size;
import lombok.Data;

import java.util.List;

/**
 * 资源新增/编辑 DTO
 */
@Data
@Schema(description = "资源录入参数")
public class ResourceDTO {

    @NotBlank(message = "标题不能为空")
    @Size(min = 5, max = 200, message = "标题长度必须在5-200字符之间")
    @Schema(description = "标题", required = true)
    private String title;

    @NotBlank(message = "类型不能为空")
    @Schema(description = "类型：video/article/project/card/quiz", required = true)
    private String type;

    @Schema(description = "难度：beginner/intermediate/advanced", example = "beginner")
    private String difficulty = "beginner";

    @NotEmpty(message = "技能标签不能为空")
    @Schema(description = "技能标签列表", required = true)
    private List<String> tags;

    @Schema(description = "资源URL")
    private String url;

    @Schema(description = "时长（分钟）", example = "30")
    private Integer durationMinutes = 30;

    @Size(max = 1000, message = "描述不能超过1000字符")
    @Schema(description = "资源描述")
    private String description;
}
