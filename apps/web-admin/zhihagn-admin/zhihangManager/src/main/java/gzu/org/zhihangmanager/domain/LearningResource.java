package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import com.baomidou.mybatisplus.extension.handlers.JacksonTypeHandler; // 1. 引入处理器
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;
import java.util.List; // 2. 引入List

/**
 * 学习资源/微课实体
 */
@Data
@TableName(value = "learning_resources", autoResultMap = true) // 3. 开启 autoResultMap
@Schema(description = "学习资源/微课")
public class LearningResource implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "资源ID")
    @TableId(value = "resource_id", type = IdType.AUTO)
    private Long resourceId;

    @Schema(description = "标题")
    @TableField("title")
    private String title;

    @Schema(description = "类型：video-视频课程, article-图文教程, project-实战项目, card-知识卡片, quiz-测验题")
    @TableField("type")
    private String type;

    @Schema(description = "资源URL")
    @TableField("url")
    private String url;

    @Schema(description = "技能标签（JSON数组）")
    @TableField(value = "tags", typeHandler = gzu.org.zhihangmanager.config.JsonbTypeHandler.class)
    private List<String> tags;

    @Schema(description = "难度：beginner-初级, intermediate-中级, advanced-高级")
    @TableField("difficulty")
    private String difficulty;

    @Schema(description = "时长（分钟）")
    @TableField("duration_minutes")
    private Integer durationMinutes;

    @Schema(description = "资源描述")
    @TableField("description")
    private String description;

    @Schema(description = "浏览量/学习人数")
    @TableField("view_count")
    private Integer viewCount;

    @Schema(description = "推荐顺序（数值越小越靠前）")
    @TableField("sort_order")
    private Integer sortOrder;

    @Schema(description = "创建时间")
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;
}
