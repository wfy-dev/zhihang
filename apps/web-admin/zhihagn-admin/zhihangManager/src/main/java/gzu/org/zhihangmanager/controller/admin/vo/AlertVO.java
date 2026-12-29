package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

/**
 * 告警大盘展示 VO
 */
@Data
@Schema(description = "告警信息展示对象")
public class AlertVO {

    @Schema(description = "告警ID")
    private Long alertId;

    @Schema(description = "告警级别 (P0:致命, P1:严重, P2:警告, P3:提示)")
    private String level;

    @Schema(description = "告警来源 (service_monitor:服务监控, behavior_monitor:行为监控, system_check:系统检测, manual_report:人工上报)")
    private String source;

    @Schema(description = "关联服务名称")
    private String serviceName;

    @Schema(description = "告警消息内容")
    private String message;

    @Schema(description = "告警状态 (active:待处理, acknowledged:处理中, resolved:已解决)")
    private String status;

    @Schema(description = "处理人ID")
    private Long handlerId;

    @Schema(description = "处理人姓名")
    private String handlerName;

    @Schema(description = "监管目标用户ID")
    private Long targetUserId;

    @Schema(description = "监管目标IP")
    private String targetIp;

    @Schema(description = "监管目标类型 (company/hr/jobseeker/ip/job)")
    private String targetType;

    @Schema(description = "触发规则名称")
    private String ruleName;

    @Schema(description = "证据链JSON")
    private String evidence;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "指派时间")
    private Date assignedAt;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "创建时间")
    private Date createdAt;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "解决时间")
    private Date resolvedAt;
    
    @Schema(description = "处理备注")
    private String resolveNote;
}
