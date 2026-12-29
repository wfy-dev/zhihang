package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName("audit_records")
@Schema(description = "审核记录实体")
public class AuditRecord {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "审核记录ID")
    private Long auditId;
    
    @Schema(description = "目标类型（company/experience等）")
    private String targetType;
    
    @Schema(description = "目标ID")
    private Long targetId;
    
    @Schema(description = "审核动作", allowableValues = {"approved", "rejected"})
    private String action;
    
    @Schema(description = "驳回原因")
    private String reason;
    
    @Schema(description = "审核人ID")
    private Long auditorId;
    
    @Schema(description = "创建时间")
    private Date createdAt;
}
