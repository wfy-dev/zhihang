package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 创建备份DTO
 */
@Data
@Schema(description = "创建备份参数")
public class CreateBackupDTO {
    
    @NotBlank(message = "备份名称不能为空")
    @Schema(description = "备份名称", required = true)
    private String backupName;
    
    @NotBlank(message = "备份类型不能为空")
    @Schema(description = "备份类型(full:全量/incremental:增量)", required = true)
    private String backupType;
    
    @NotBlank(message = "存储类型不能为空")
    @Schema(description = "存储类型(hot:热备/cold:冷备)", required = true)
    private String storageType;
    
    @NotBlank(message = "备份范围不能为空")
    @Schema(description = "备份范围(database/file/config,多个用逗号分隔)", required = true)
    private String backupScope;
    
    @NotNull(message = "保留天数不能为空")
    @Schema(description = "保留天数", required = true)
    private Integer retentionDays;
}
