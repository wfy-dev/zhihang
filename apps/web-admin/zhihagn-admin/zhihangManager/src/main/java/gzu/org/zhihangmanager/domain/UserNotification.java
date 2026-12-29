package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("user_notifications")
public class UserNotification {
    @TableId(type = IdType.AUTO)
    private Long notificationId;
    private Long userId;
    private String bizType;
    private Long bizId;
    private String title;
    private String content;
    private Boolean isRead;
    private Date readAt;
    private Date createdAt;
}