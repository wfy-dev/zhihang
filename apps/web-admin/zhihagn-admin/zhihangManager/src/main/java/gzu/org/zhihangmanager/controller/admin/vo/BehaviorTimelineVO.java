package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Schema(description = "用户行为日志时光轴VO - 包含关联实体名称")
@Data
public class BehaviorTimelineVO {
    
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
    
    @Schema(description = "目标名称（动态匹配：岗位名/公司名/文章标题等）")
    private String targetName;
    
    @Schema(description = "动作文本（可读性转换，例如：投递了岗位）")
    private String actionText;
    
    @Schema(description = "停留时长（秒）")
    private Integer durationSeconds;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "行为时间")
    private Date actionTime;
}