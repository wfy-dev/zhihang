package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 公共面试题库实体
 */
@Data
@TableName("question_bank")
@Schema(description = "公共面试题目")
public class QuestionBank implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "题目ID")
    @TableId(value = "question_id", type = IdType.AUTO)
    private Long questionId;

    @Schema(description = "题目分类")
    @TableField("category")
    private String category;

    @Schema(description = "难度等级（1-5星）")
    @TableField("difficulty")
    private Integer difficulty;

    @Schema(description = "题目内容")
    @TableField("question_text")
    private String questionText;

    @Schema(description = "参考答案")
    @TableField("reference_answer")
    private String referenceAnswer;

    @Schema(description = "使用次数")
    @TableField("usage_count")
    private Integer usageCount;

    @Schema(description = "平均得分")
    @TableField("avg_score")
    private BigDecimal avgScore;

    @Schema(description = "区分度")
    @TableField("discrimination")
    private BigDecimal discrimination;

    @Schema(description = "创建时间")
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @Schema(description = "更新时间")
    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
