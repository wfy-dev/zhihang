package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.*;
import lombok.Data;

/**
 * 题目新增/编辑 DTO
 */
@Data
@Schema(description = "题目录入参数")
public class QuestionDTO {

    @NotBlank(message = "题目分类不能为空")
    @Schema(description = "题目分类", required = true)
    private String category;

    @NotNull(message = "难度等级不能为空")
    @Min(value = 1, message = "难度等级最小为1")
    @Max(value = 5, message = "难度等级最大为5")
    @Schema(description = "难度等级（1-5星）", required = true)
    private Integer difficulty;

    @NotBlank(message = "题目内容不能为空")
    @Size(min = 5, max = 1000, message = "题目长度必须在5-1000字符之间")
    @Schema(description = "题目内容", required = true)
    private String questionText;

    @Size(max = 2000, message = "参考答案不能超过2000字符")
    @Schema(description = "参考答案")
    private String referenceAnswer;
}
