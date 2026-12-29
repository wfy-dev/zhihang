package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
@Schema(description = "岗位下架处罚DTO")
public class JobBanDTO {
    
    @NotNull(message = "岗位ID不能为空")
    @Schema(description = "岗位ID", required = true, example = "456")
    private Long jobId;
    
    @NotBlank(message = "违规类型不能为空")
    @Schema(description = "违规类型", required = true, example = "虚假招聘")
    private String violationType;
    
    @NotBlank(message = "下架原因不能为空")
    @Schema(description = "下架原因", required = true, example = "该岗位存在薪资虚标、岗位要求与实际不符等违规行为")
    private String banReason;
}
