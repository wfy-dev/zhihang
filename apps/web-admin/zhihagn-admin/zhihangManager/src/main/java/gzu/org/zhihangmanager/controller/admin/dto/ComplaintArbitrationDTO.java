package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
@Schema(description = "客诉仲裁DTO")
public class ComplaintArbitrationDTO {
    
    @NotNull(message = "客诉ID不能为空")
    @Schema(description = "客诉ID", required = true, example = "789")
    private Long complaintId;
    
    @NotBlank(message = "仲裁书不能为空")
    @Schema(description = "仲裁书内容", required = true, example = "经调查，该岗位存在虚假宣传行为，判定投诉成立。")
    private String verdict;
    
    @Schema(description = "是否下架岗位", example = "true")
    private Boolean shouldBanJob = false;
    
    @Schema(description = "扣除信用分数", example = "15")
    private Integer deductScore = 0;
}
