package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Schema(description = "岗位下架处罚历史VO")
public class JobBanHistoryVO {
    
    @Schema(description = "操作日志ID")
    private Long logId;
    
    @Schema(description = "操作人ID")
    private Long operatorId;
    
    @Schema(description = "违规类型")
    private String violationType;
    
    @Schema(description = "下架原因")
    private String banReason;
    
    @Schema(description = "操作时间")
    private LocalDateTime createdAt;
}
