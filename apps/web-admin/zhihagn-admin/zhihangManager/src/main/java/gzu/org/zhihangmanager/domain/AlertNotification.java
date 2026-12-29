package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 告警通知记录实体
 */
@Data
@TableName("alert_notifications")
@Schema(description = "告警通知记录")
public class AlertNotification {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "通知ID")
    private Long notificationId;
    
    @Schema(description = "关联告警ID")
    private Long alertId;
    
    @Schema(description = "通知类型：inbox/email/sms/webhook")
    private String notifyType;
    
    @Schema(description = "接收人ID")
    private Long recipientId;
    
    @Schema(description = "接收邮箱")
    private String recipientEmail;
    
    @Schema(description = "发送状态：pending/sent/failed")
    private String status;
    
    @Schema(description = "发送时间")
    private LocalDateTime sentAt;
    
    @Schema(description = "错误信息")
    private String errorMessage;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
}
