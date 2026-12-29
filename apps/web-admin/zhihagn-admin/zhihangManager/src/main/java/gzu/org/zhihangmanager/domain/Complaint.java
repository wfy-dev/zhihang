package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName(value = "complaints", autoResultMap = true)
@Schema(description = "投诉实体")
public class Complaint {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "投诉ID")
    private Long complaintId;
    
    @Schema(description = "投诉人ID")
    private Long complainantId;
    
    @Schema(description = "目标类型 (company/job/user/post)")
    private String targetType;
    
    @Schema(description = "目标ID")
    private Long targetId;
    
    @Schema(description = "投诉原因")
    private String reason;
    
    @Schema(description = "证据 (JSON格式)")
    @TableField(value = "evidence", typeHandler = gzu.org.zhihangmanager.config.JsonbTypeHandler.class)
    private Object evidence;
    
    @Schema(description = "投诉状态", allowableValues = {"pending", "processing", "resolved", "rejected"})
    private String status;
    
    @Schema(description = "裁决结果")
    private String verdict;
    
    @Schema(description = "处理人ID")
    private Long processedBy;
    
    @Schema(description = "创建时间")
    private Date createdAt;
    
    @Schema(description = "解决时间")
    private Date resolvedAt;
}
