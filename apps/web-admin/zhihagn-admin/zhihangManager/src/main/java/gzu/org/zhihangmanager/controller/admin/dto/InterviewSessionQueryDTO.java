package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 面试会话查询DTO
 */
@Data
@Schema(description = "面试会话分页查询参数")
public class InterviewSessionQueryDTO {
    
    @NotNull(message = "页码不能为空")
    @Schema(description = "页码", example = "1", defaultValue = "1")
    private Integer pageNum = 1;
    
    @NotNull(message = "每页大小不能为空")
    @Schema(description = "每页大小", example = "20", defaultValue = "20")
    private Integer pageSize = 20;
    
    @Schema(description = "开始时间", example = "2026-05-01 00:00:00")
    private String startTime;
    
    @Schema(description = "结束时间", example = "2026-05-31 23:59:59")
    private String endTime;
    
    @Schema(description = "偏差率阈值（%）", example = "20")
    private Integer deviationThreshold;
    
    @Schema(description = "标注状态", allowableValues = {"pending", "completed"}, example = "pending")
    private String annotationStatus;
}
