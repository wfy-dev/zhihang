package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName("alerts")
@Schema(description = "系统告警实体(P0-P3分级)")
public class Alert {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "告警ID")
    private Long alertId;
    
    @Schema(description = "告警级别 (P0:致命/P1:严重/P2:警告/P3:提示)")
    private String level;
    
    @Schema(description = "告警来源 (service_monitor:服务监控/behavior_monitor:行为监控/system_check:系统检测/manual_report:人工上报)")
    private String source;
    
    @Schema(description = "告警消息内容")
    private String message;
    
    @Schema(description = "关联服务名称")
    private String serviceName;
    
    @Schema(description = "告警状态 (active:待处理/acknowledged:处理中/resolved:已解决)")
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
    
    @Schema(description = "指派时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date assignedAt;
    
    @Schema(description = "解决时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date resolvedAt;
    
    @Schema(description = "处理备注")
    private String resolveNote;
    
    @Schema(description = "创建时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createdAt;
}
