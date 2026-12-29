package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

/**
 * 资讯新增/编辑 DTO
 */
@Data
@Schema(description = "资讯录入参数")
public class NewsDTO {

    @NotBlank(message = "标题不能为空")
    @Size(min = 5, max = 200, message = "标题长度必须在5-200字符之间")
    @Schema(description = "标题", required = true)
    private String title;

    @NotBlank(message = "分类不能为空")
    @Schema(description = "分类：industry_trend/salary_report/job_fair/policy/tips/other", required = true)
    private String category;

    @Schema(description = "目标角色：all/seeker/company", example = "all")
    private String targetRole = "all";

    @NotBlank(message = "内容不能为空")
    @Size(min = 10, message = "内容长度不能少于10字符")
    @Schema(description = "内容", required = true)
    private String content;

    @Size(max = 500, message = "摘要不能超过500字符")
    @Schema(description = "摘要")
    private String summary;
}
