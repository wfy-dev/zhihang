package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 资源查询 DTO
 */
@Data
@Schema(description = "资源查询参数")
public class ResourceQueryDTO {

    @Schema(description = "资源类型：video/article/project/card/quiz")
    private String type;

    @Schema(description = "难度等级：beginner/intermediate/advanced")
    private String difficulty;

    @Schema(description = "技能标签")
    private String tag;

    @Schema(description = "关键词（搜索标题）")
    private String keyword;

    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页大小", example = "20")
    private Integer pageSize = 20;
}
