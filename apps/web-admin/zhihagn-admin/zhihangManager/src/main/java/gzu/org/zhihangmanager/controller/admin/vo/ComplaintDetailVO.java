package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Schema(description = "客诉详情与证据链VO")
public class ComplaintDetailVO {
    
    @Schema(description = "客诉ID")
    private Long complaintId;
    
    @Schema(description = "举报人ID")
    private Long complainantId;
    
    @Schema(description = "举报人姓名")
    private String complainantName;
    
    @Schema(description = "目标类型", allowableValues = {"company", "job", "user", "post"})
    private String targetType;
    
    @Schema(description = "目标ID")
    private Long targetId;
    
    @Schema(description = "投诉原因")
    private String reason;
    
    @Schema(description = "证据（JSON格式）")
    private Object evidence;
    
    @Schema(description = "客诉状态", allowableValues = {"pending", "processing", "resolved", "rejected"})
    private String status;
    
    @Schema(description = "仲裁书")
    private String verdict;
    
    // === 涉事对象实时信息 ===
    
    @Schema(description = "涉事企业名称")
    private String companyName;
    
    @Schema(description = "涉事企业当前信用分")
    private Integer companyCreditScore;
    
    @Schema(description = "涉事岗位标题")
    private String jobTitle;
    
    @Schema(description = "涉事岗位当前状态", allowableValues = {"pending", "active", "closed", "rejected"})
    private String jobStatus;
}
