package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.math.BigDecimal;
import java.util.Date;

/**
 * 标注任务VO
 */
@Data
@Schema(description = "标注任务展示对象")
public class AnnotationTaskVO {
    
    @Schema(description = "任务ID")
    private Long taskId;
    
    @Schema(description = "会话ID")
    private Long sessionId;
    
    @Schema(description = "求职者姓名")
    private String candidateName;
    
    @Schema(description = "应聘岗位")
    private String jobTitle;
    
    @Schema(description = "指派HR姓名")
    private String hrName;
    
    @Schema(description = "标注说明")
    private String instruction;
    
    @Schema(description = "任务状态（pending/completed）")
    private String status;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "指派时间")
    private Date assignedAt;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "完成时间")
    private Date completedAt;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "截止时间")
    private Date annotationDeadline;
    
    @Schema(description = "标注质量分")
    private BigDecimal qualityScore;
    
    @Schema(description = "标注备注")
    private String comment;
}
