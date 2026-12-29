package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.math.BigDecimal;
import java.util.Date;

/**
 * 面试会话实体类
 */
@Data
@TableName("interview_sessions")
@Schema(description = "面试会话")
public class InterviewSession {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "会话ID")
    private Long sessionId;
    
    @Schema(description = "求职者ID")
    private Long userId;
    
    @Schema(description = "HR模板ID")
    private Long hrTemplateId;
    
    @Schema(description = "面试模式（online/offline/phone）")
    private String mode;
    
    @Schema(description = "是否压力面试")
    private Boolean isPressure;
    
    @Schema(description = "当前阶段")
    private String currentStage;
    
    @Schema(description = "开始时间")
    private Date startTime;
    
    @Schema(description = "结束时间")
    private Date endTime;
    
    @Schema(description = "状态（pending/in_progress/paused/completed/interrupted）")
    private String status;
    
    @Schema(description = "视频URL")
    private String videoUrl;
    
    @Schema(description = "AI总评分")
    private BigDecimal totalScore;
    
    @TableField(fill = FieldFill.INSERT)
    @Schema(description = "创建时间")
    private Date createdAt;
    
    @TableField(fill = FieldFill.INSERT_UPDATE)
    @Schema(description = "更新时间")
    private Date updatedAt;
    
    @Schema(description = "删除时间（软删除）")
    private Date deletedAt;
}
