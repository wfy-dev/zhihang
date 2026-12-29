package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * 系统公告/资讯实体
 */
@Data
@TableName("system_announcements")
@Schema(description = "系统公告/行业资讯")
public class SystemAnnouncement implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "公告ID")
    @TableId(value = "announcement_id", type = IdType.AUTO)
    private Long announcementId;

    @Schema(description = "标题")
    @TableField("title")
    private String title;

    @Schema(description = "内容")
    @TableField("content")
    private String content;

    @Schema(description = "摘要")
    @TableField("summary")
    private String summary;

    @Schema(description = "分类：industry_trend-行业趋势, salary_report-薪资报告, job_fair-招聘会通知, policy-政策解读, tips-求职技巧, other-其他")
    @TableField("category")
    private String category;

    @Schema(description = "目标角色：all-所有用户, seeker-仅求职者, company-仅企业HR")
    @TableField("target_role")
    private String targetRole;

    @Schema(description = "状态：draft-草稿, scheduled-待发布, published-已发布, offline-已下架")
    @TableField("status")
    private String status;

    @Schema(description = "发布者ID")
    @TableField("publisher_id")
    private Long publisherId;

    @Schema(description = "发布者姓名（关联查询）")
    @TableField(exist = false)
    private String publisherName;

    @Schema(description = "发布时间")
    @TableField("publish_time")
    private LocalDateTime publishTime;

    @Schema(description = "创建时间")
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @Schema(description = "更新时间")
    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
