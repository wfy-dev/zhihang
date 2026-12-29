package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 备份恢复测试记录实体
 */
@Data
@TableName("backup_restore_tests")
@Schema(description = "备份恢复测试记录")
public class BackupRestoreTest {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "测试ID")
    private Long testId;
    
    @Schema(description = "关联备份ID")
    private Long backupId;
    
    @Schema(description = "测试类型：auto/manual/scheduled")
    private String testType;
    
    @Schema(description = "测试状态：pending/running/success/failed/cancelled")
    private String testStatus;
    
    @Schema(description = "开始时间")
    private LocalDateTime startTime;
    
    @Schema(description = "结束时间")
    private LocalDateTime endTime;
    
    @Schema(description = "测试耗时（秒）")
    private Integer durationSeconds;
    
    @Schema(description = "数据完整性检查是否通过")
    private Boolean dataIntegrityCheck;
    
    @Schema(description = "检查的表数量")
    private Integer tablesChecked;
    
    @Schema(description = "通过的表数量")
    private Integer tablesPassed;
    
    @Schema(description = "检查的记录数")
    private Long recordsChecked;
    
    @Schema(description = "校验和是否匹配")
    private Boolean checksumMatch;
    
    @Schema(description = "测试报告（JSON格式）")
    private String testReport;
    
    @Schema(description = "错误信息")
    private String errorMessage;
    
    @Schema(description = "操作人ID")
    private Long operatorId;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
