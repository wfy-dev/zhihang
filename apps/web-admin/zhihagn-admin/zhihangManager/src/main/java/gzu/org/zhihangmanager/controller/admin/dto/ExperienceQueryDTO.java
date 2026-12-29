package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 面经查询 DTO
 */
@Data
@Schema(description = "面经查询参数")
public class ExperienceQueryDTO {

    @Schema(description = "审核状态：pending/approved/rejected/offline")
    private String status;

    @Schema(description = "面试企业")
    private String companyName;

    @Schema(description = "职位类别")
    private String jobCategory;

    @Schema(description = "标题关键词")
    private String keyword;

    @Schema(description = "是否精华")
    private Boolean isEssence;

    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页大小", example = "20")
    private Integer pageSize = 20;
}
