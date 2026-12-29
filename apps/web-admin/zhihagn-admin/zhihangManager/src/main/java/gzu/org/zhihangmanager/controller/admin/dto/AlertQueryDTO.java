package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 告警查询请求 DTO
 */
@Data
@Schema(description = "告警大盘查询参数")
public class AlertQueryDTO {

    @Schema(description = "页码（从1开始）", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页条数", example = "20")
    private Integer pageSize = 20;

    @Schema(description = "告警级别筛选 (P0:致命, P1:严重, P2:警告, P3:提示)，不传则查全部")
    private String level;

    @Schema(description = "告警来源筛选 (service_monitor:服务监控, behavior_monitor:行为监控, system_check:系统检测, manual_report:人工上报)")
    private String source;

    @Schema(description = "告警状态筛选 (active:待处理, acknowledged:处理中, resolved:已解决)，不传则查全部")
    private String status;
    
    @Schema(description = "服务名称筛选")
    private String serviceName;
}