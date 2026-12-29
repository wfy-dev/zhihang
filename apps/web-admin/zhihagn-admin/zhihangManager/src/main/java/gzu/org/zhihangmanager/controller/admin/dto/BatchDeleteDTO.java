package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量删除 DTO
 */
@Data
@Schema(description = "批量删除参数")
public class BatchDeleteDTO {

    @NotEmpty(message = "删除ID列表不能为空")
    @Schema(description = "要删除的题目ID列表", required = true)
    private List<Long> ids;
}
