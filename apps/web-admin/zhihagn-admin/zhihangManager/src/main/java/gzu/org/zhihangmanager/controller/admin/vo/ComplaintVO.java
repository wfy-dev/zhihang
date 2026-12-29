package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.Date;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Schema(description = "客诉工单VO")
public class ComplaintVO {
    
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
    
    @Schema(description = "目标名称（企业名或岗位名）")
    private String targetName;
    
    @Schema(description = "投诉原因")
    private String reason;
    
    @Schema(description = "客诉状态", allowableValues = {"pending", "processing", "resolved", "rejected"})
    private String status;
    
    @Schema(description = "创建时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createdAt;
}
