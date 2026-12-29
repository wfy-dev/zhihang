package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 模型训练调度配置实体
 */
@Data
@TableName("model_training_schedules")
@Schema(description = "模型训练调度配置")
public class ModelTrainingSchedule {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "调度ID")
    private Long scheduleId;
    
    @Schema(description = "模型名称")
    private String modelName;
    
    @Schema(description = "Cron表达式")
    private String cronExpression;
    
    @Schema(description = "是否启用")
    private Boolean isActive;
    
    @Schema(description = "上次执行时间")
    private LocalDateTime lastRunTime;
    
    @Schema(description = "下次执行时间")
    private LocalDateTime nextRunTime;
    
    @Schema(description = "训练参数配置（JSON）")
    private String trainingParams;
    
    @Schema(description = "调度描述")
    private String description;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
