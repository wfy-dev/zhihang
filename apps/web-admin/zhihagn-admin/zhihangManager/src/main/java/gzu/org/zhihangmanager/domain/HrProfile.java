package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName("hr_profiles")
@Schema(description = "HR档案实体")
public class HrProfile {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "HR档案ID")
    private Long hrId;
    
    @Schema(description = "用户ID")
    private Long userId;
    
    @Schema(description = "企业ID")
    private Long companyId;
    
    @Schema(description = "岗位名称")
    private String position;
    
    @Schema(description = "认证状态", allowableValues = {"pending", "approved", "rejected"})
    private String authStatus;
    
    @Schema(description = "认证材料（JSONB格式）")
    private Object authMaterials;
    
    @Schema(description = "信用分")
    private Integer creditScore;
    
    @Schema(description = "创建时间")
    private Date createdAt;
    
    @Schema(description = "更新时间")
    private Date updatedAt;
}
