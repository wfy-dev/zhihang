package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 标注任务实体类
 * 对应数据库表: annotations
 */
@Data
@TableName("annotations")
@Schema(description = "标注任务实体")
public class AnnotationTask {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "任务ID")
    private Long annotationId;
    
    @Schema(description = "问答记录ID")
    private Long qaId;
    
    @Schema(description = "HR ID（负责标注的HR）")
    private Long hrId;
    
    @Schema(description = "任务状态（pending/completed）")
    private String status;
    
    @Schema(description = "标注内容/说明")
    private String annotationContent;
    
    @Schema(description = "是否已指派")
    private Boolean isAssignedAnnotation;
    
    @Schema(description = "标注截止时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private LocalDateTime annotationDeadline;
    
    @TableField(fill = FieldFill.INSERT)
    @Schema(description = "创建时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private LocalDateTime createdAt;
    
    @TableField(fill = FieldFill.INSERT_UPDATE)
    @Schema(description = "更新时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private LocalDateTime updatedAt;
}
