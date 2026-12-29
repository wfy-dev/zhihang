package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 模型训练任务实体
 */
@Data
@TableName("model_training_tasks")
@Schema(description = "模型训练任务")
public class ModelTrainingTask {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "任务ID")
    private Long taskId;
    
    @Schema(description = "模型名称")
    private String modelName;
    
    @Schema(description = "触发类型：manual/scheduled/auto")
    private String triggerType;
    
    @Schema(description = "任务状态：pending/running/success/failed/cancelled")
    private String status;
    
    @Schema(description = "训练进度（0-100）")
    private Integer progress;
    
    @Schema(description = "开始时间")
    private LocalDateTime startTime;
    
    @Schema(description = "结束时间")
    private LocalDateTime endTime;
    
    @Schema(description = "训练耗时（秒）")
    private Integer durationSeconds;
    
    @Schema(description = "训练日志路径")
    private String logPath;
    
    @Schema(description = "错误信息")
    private String errorMessage;
    
    @Schema(description = "训练参数配置（JSON）")
    private String trainingParams;
    
    @Schema(description = "操作人ID")
    private Long operatorId;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
