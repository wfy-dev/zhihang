package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 模型训练任务VO
 */
@Data
@Schema(description = "模型训练任务视图对象")
public class TrainingTaskVO {
    
    @Schema(description = "任务ID")
    private Long taskId;
    
    @Schema(description = "模型名称")
    private String modelName;
    
    @Schema(description = "触发类型：manual/scheduled/auto")
    private String triggerType;
    
    @Schema(description = "触发类型描述")
    private String triggerTypeDesc;
    
    @Schema(description = "任务状态：pending/running/success/failed/cancelled")
    private String status;
    
    @Schema(description = "任务状态描述")
    private String statusDesc;
    
    @Schema(description = "训练进度（0-100）")
    private Integer progress;
    
    @Schema(description = "开始时间")
    private LocalDateTime startTime;
    
    @Schema(description = "结束时间")
    private LocalDateTime endTime;
    
    @Schema(description = "训练耗时（秒）")
    private Integer durationSeconds;
    
    @Schema(description = "训练耗时描述")
    private String durationDesc;
    
    @Schema(description = "错误信息")
    private String errorMessage;
    
    @Schema(description = "操作人ID")
    private Long operatorId;
    
    @Schema(description = "操作人姓名")
    private String operatorName;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
}
