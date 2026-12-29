package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

/**
 * HR标注实体类
 */
@Data
@TableName("annotations")
@Schema(description = "HR标注")
public class Annotation {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "标注ID")
    private Long annotationId;
    
    @Schema(description = "问答ID")
    private Long qaId;
    
    @Schema(description = "HR ID")
    private Long hrId;
    
    @Schema(description = "质量评分（1-100）")
    private Integer qualityScore;
    
    @Schema(description = "标签（JSON格式）")
    private Object tags;
    
    @Schema(description = "评语")
    private String comment;
    
    @TableField(fill = FieldFill.INSERT)
    @Schema(description = "创建时间")
    private Date createdAt;
}
