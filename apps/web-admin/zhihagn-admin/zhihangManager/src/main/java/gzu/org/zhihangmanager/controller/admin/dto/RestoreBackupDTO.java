package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

/**
 * 恢复备份DTO
 */
@Data
@Schema(description = "恢复备份参数")
public class RestoreBackupDTO {
    
    @NotNull(message = "备份ID不能为空")
    @Schema(description = "备份ID", required = true)
    private Long backupId;
    
    @NotNull(message = "请确认覆盖风险")
    @Schema(description = "是否确认覆盖现有数据", required = true)
    private Boolean confirmOverwrite;
}
