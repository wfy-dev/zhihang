package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
@Schema(description = "企业信用分调整DTO")
public class CompanyCreditAdjustDTO {
    
    @NotNull(message = "企业ID不能为空")
    @Schema(description = "企业ID", required = true, example = "123")
    private Long companyId;
    
    @NotNull(message = "调整分值不能为空")
    @Schema(description = "调整分值（正数为加分，负数为减分）", required = true, example = "-10")
    private Integer adjustScore;
    
    @NotBlank(message = "调整原因不能为空")
    @Schema(description = "调整原因", required = true, example = "该企业存在多次虚假招聘行为")
    private String reason;
}
