package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量企业资质审核DTO
 */
@Data
@Schema(description = "批量企业资质审核参数")
public class BatchCompanyAuditDTO {

    @NotEmpty(message = "企业ID列表不能为空")
    @Schema(description = "企业ID列表", required = true)
    private List<Long> companyIds;

    @NotBlank(message = "审核结果不能为空")
    @Schema(description = "审核结果(approved:通过/rejected:驳回)", required = true)
    private String auditResult;

    @Schema(description = "驳回原因（仅当auditResult为rejected时需要）")
    private String rejectReason;
}
