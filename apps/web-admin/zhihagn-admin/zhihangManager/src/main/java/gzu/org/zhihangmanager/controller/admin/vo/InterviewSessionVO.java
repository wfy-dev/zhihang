package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.math.BigDecimal;
import java.util.Date;

/**
 * 面试会话VO（含人机评分信息）
 */
@Data
@Schema(description = "面试会话展示对象")
public class InterviewSessionVO {
    
    @Schema(description = "会话ID")
    private Long sessionId;
    
    @Schema(description = "求职者姓名")
    private String candidateName;
    
    @Schema(description = "应聘岗位")
    private String jobTitle;
    
    @Schema(description = "AI评分")
    private BigDecimal aiScore;
    
    @Schema(description = "HR标注分")
    private BigDecimal hrScore;
    
    @Schema(description = "偏差值")
    private BigDecimal deviation;
    
    @Schema(description = "标注状态（pending/completed）")
    private String annotationStatus;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "面试时间")
    private Date interviewTime;
    
    @Schema(description = "面试时长（分钟）")
    private Integer duration;
    
    @Schema(description = "面试官")
    private String interviewer;
    
    @Schema(description = "面试结果")
    private String result;
    
    @Schema(description = "评价摘要")
    private String summary;
}
