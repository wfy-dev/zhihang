package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Schema(description = "企业审核请求DTO")
@Data
public class CompanyAuditDTO {
    
    @Schema(description = "企业ID", requiredMode = Schema.RequiredMode.REQUIRED, example = "1")
    private Long companyId;
    
    @Schema(description = "审核动作", requiredMode = Schema.RequiredMode.REQUIRED, allowableValues = {"approved", "rejected"}, example = "approved")
    private String action;
    
    @Schema(description = "驳回原因（仅当 action='rejected' 时必填）", example = "营业执照不清晰")
    private String reason;
}
