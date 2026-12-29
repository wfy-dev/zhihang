package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * 面试面经实体
 */
@Data
@TableName("interview_experiences")
@Schema(description = "面试面经")
public class InterviewExperience implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "面经ID")
    @TableId(value = "post_id", type = IdType.AUTO)
    private Long postId;

    @Schema(description = "用户ID")
    @TableField("user_id")
    private Long userId;

    @Schema(description = "作者姓名（关联查询）")
    @TableField(exist = false)
    private String userName;

    @Schema(description = "面试企业")
    @TableField("company_name")
    private String companyName;

    @Schema(description = "职位类别")
    @TableField("job_category")
    private String jobCategory;

    @Schema(description = "标题")
    @TableField("title")
    private String title;

    @Schema(description = "面经内容")
    @TableField("content")
    private String content;

    @Schema(description = "摘要")
    @TableField("summary")
    private String summary;

    @Schema(description = "点赞数")
    @TableField("likes")
    private Integer likes;

    @Schema(description = "收藏数")
    @TableField("collects")
    private Integer collects;

    @Schema(description = "浏览量")
    @TableField("views")
    private Integer views;

    @Schema(description = "审核状态：pending-待审核, approved-已通过, rejected-已拒绝, offline-已下架")
    @TableField("status")
    private String status;

    @Schema(description = "是否精华")
    @TableField("is_essence")
    private Boolean isEssence;

    @Schema(description = "精华置顶过期时间")
    @TableField("essence_expire_time")
    private LocalDateTime essenceExpireTime;

    @Schema(description = "推荐语")
    @TableField("recommend_reason")
    private String recommendReason;

    @Schema(description = "删除时间（软删除）")
    @TableField("deleted_at")
    private LocalDateTime deletedAt;

    @Schema(description = "创建时间")
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @Schema(description = "更新时间")
    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
