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
@Schema(description = "信用变更流水项VO")
public class CreditChangeItemVO {
    
    @Schema(description = "事件ID")
    private Long eventId;
    
    @Schema(description = "事件类型", allowableValues = {"complaint_resolved", "manual_adjustment"})
    private String eventType;
    
    @Schema(description = "事件描述")
    private String description;
    
    @Schema(description = "分值变化（正数为加分，负数为减分）")
    private Integer scoreChange;
    
    @Schema(description = "变更原因/裁决结果")
    private String reason;
    
    @Schema(description = "操作人ID（手动调整时）")
    private Long operatorId;
    
    @Schema(description = "发生时间")
    private LocalDateTime occurredAt;
}
