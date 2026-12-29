package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName("user_behavior_logs")
@Schema(description = "用户行为记录实体")
public class UserBehaviorLog {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "日志ID")
    private Long logId;
    
    @Schema(description = "用户ID")
    private Long userId;
    
    @Schema(description = "行为类型 (view:浏览, search:搜索, share:分享, collect:收藏, apply:申请)")
    private String actionType;
    
    @Schema(description = "目标类型 (job:职位, experience:经验, company:公司, resource:资源)")
    private String targetType;
    
    @Schema(description = "目标ID")
    private Long targetId;
    
    @Schema(description = "停留时长（秒）")
    private Integer durationSeconds;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "行为时间")
    private Date actionTime;
}
