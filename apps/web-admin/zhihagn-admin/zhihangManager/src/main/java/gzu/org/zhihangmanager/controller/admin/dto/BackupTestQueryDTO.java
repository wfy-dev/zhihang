package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.Data;

/**
 * 备份恢复测试查询DTO
 */
@Data
@Schema(description = "备份恢复测试查询条件")
public class BackupTestQueryDTO {
    
    @Schema(description = "页码", example = "1")
    @Min(value = 1, message = "页码必须大于0")
    private Integer pageNum = 1;
    
    @Schema(description = "每页大小", example = "10")
    @Min(value = 1, message = "每页大小必须大于0")
    @Max(value = 100, message = "每页大小不能超过100")
    private Integer pageSize = 10;
    
    @Schema(description = "测试类型：auto/manual/scheduled")
    private String testType;
    
    @Schema(description = "测试状态：pending/running/success/failed/cancelled")
    private String testStatus;
    
    @Schema(description = "关联备份ID")
    private Long backupId;
    
    @Schema(description = "数据完整性检查是否通过")
    private Boolean dataIntegrityCheck;
    
    @Schema(description = "校验和是否匹配")
    private Boolean checksumMatch;
}
