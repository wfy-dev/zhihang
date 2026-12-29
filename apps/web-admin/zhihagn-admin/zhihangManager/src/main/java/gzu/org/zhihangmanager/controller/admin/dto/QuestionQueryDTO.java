package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 题目查询 DTO
 */
@Data
@Schema(description = "题目查询参数")
public class QuestionQueryDTO {

    @Schema(description = "题目分类")
    private String category;

    @Schema(description = "难度等级（1-5）")
    private Integer difficulty;

    @Schema(description = "关键词（搜索题目内容）")
    private String keyword;

    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页大小", example = "20")
    private Integer pageSize = 20;
}
