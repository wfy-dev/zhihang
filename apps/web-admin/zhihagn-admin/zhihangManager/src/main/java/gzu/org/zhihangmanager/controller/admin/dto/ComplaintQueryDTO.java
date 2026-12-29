package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "客诉工单分页查询参数")
public class ComplaintQueryDTO {
    
    @Schema(description = "页码", example = "1", defaultValue = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页大小", example = "10", defaultValue = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "客诉状态", allowableValues = {"pending", "processing", "resolved", "rejected"}, example = "pending")
    private String status;
    
    @Schema(description = "目标类型", allowableValues = {"company", "job", "user", "post"}, example = "job")
    private String targetType;
    
    @Schema(description = "开始时间", example = "2026-05-01 00:00:00")
    private String startTime;
    
    @Schema(description = "结束时间", example = "2026-05-31 23:59:59")
    private String endTime;
}
