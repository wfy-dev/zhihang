package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量客诉仲裁DTO
 */
@Data
@Schema(description = "批量客诉仲裁参数")
public class BatchComplaintArbitrationDTO {

    @NotEmpty(message = "客诉ID列表不能为空")
    @Schema(description = "客诉ID列表", required = true)
    private List<Long> complaintIds;

    @NotBlank(message = "仲裁结果不能为空")
    @Schema(description = "仲裁结果(support:支持投诉/reject:驳回投诉)", required = true)
    private String verdict;

    @Schema(description = "是否下架涉事岗位", defaultValue = "false")
    private Boolean removeJob = false;

    @Schema(description = "扣除信用分数（仅当verdict为support时需要）")
    private Integer creditDeduction;

    @Schema(description = "仲裁说明")
    private String arbitrationNote;
}
