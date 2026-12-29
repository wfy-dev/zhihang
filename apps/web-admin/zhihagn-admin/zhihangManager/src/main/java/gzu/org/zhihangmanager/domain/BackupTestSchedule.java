package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 备份测试调度配置实体
 */
@Data
@TableName("backup_test_schedules")
@Schema(description = "备份测试调度配置")
public class BackupTestSchedule {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "调度ID")
    private Long scheduleId;
    
    @Schema(description = "调度名称")
    private String scheduleName;
    
    @Schema(description = "Cron表达式")
    private String cronExpression;
    
    @Schema(description = "是否启用")
    private Boolean isActive;
    
    @Schema(description = "目标备份类型：latest/full/incremental")
    private String targetBackupType;
    
    @Schema(description = "测试后自动清理")
    private Boolean autoCleanup;
    
    @Schema(description = "是否发送通知")
    private Boolean notificationEnabled;
    
    @Schema(description = "上次执行时间")
    private LocalDateTime lastRunTime;
    
    @Schema(description = "下次执行时间")
    private LocalDateTime nextRunTime;
    
    @Schema(description = "总执行次数")
    private Integer totalRuns;
    
    @Schema(description = "成功次数")
    private Integer successRuns;
    
    @Schema(description = "调度描述")
    private String description;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
