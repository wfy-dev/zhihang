package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 标注任务查询DTO
 */
@Data
@Schema(description = "标注任务分页查询参数")
public class AnnotationTaskQueryDTO {
    
    @NotNull(message = "页码不能为空")
    @Schema(description = "页码", example = "1", defaultValue = "1")
    private Integer pageNum = 1;
    
    @NotNull(message = "每页大小不能为空")
    @Schema(description = "每页大小", example = "20", defaultValue = "20")
    private Integer pageSize = 20;
    
    @Schema(description = "HR ID（筛选特定HR的任务）", example = "67890")
    private Long hrId;
    
    @Schema(description = "任务状态", allowableValues = {"pending", "completed"}, example = "pending")
    private String status;
}
