package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 资讯查询 DTO
 */
@Data
@Schema(description = "资讯查询参数")
public class NewsQueryDTO {

    @Schema(description = "资讯分类")
    private String category;

    @Schema(description = "发布状态：draft/scheduled/published/offline")
    private String status;

    @Schema(description = "标题关键词")
    private String keyword;

    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页大小", example = "20")
    private Integer pageSize = 20;
}
