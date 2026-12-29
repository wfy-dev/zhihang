package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotEmpty;
import lombok.Data;

import java.util.List;

/**
 * 批量推送 DTO
 */
@Data
@Schema(description = "批量推送参数")
public class BatchPushDTO {

    @NotEmpty(message = "资讯ID列表不能为空")
    @Schema(description = "要推送的资讯ID列表", required = true)
    private List<Long> ids;
}
