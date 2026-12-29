package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 备份查询DTO
 */
@Data
@Schema(description = "备份查询参数")
public class BackupQueryDTO {
    
    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页条数", example = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "备份类型(full/incremental)")
    private String backupType;
    
    @Schema(description = "存储类型(hot/cold)")
    private String storageType;
    
    @Schema(description = "备份状态(pending/running/success/failed)")
    private String status;
}
