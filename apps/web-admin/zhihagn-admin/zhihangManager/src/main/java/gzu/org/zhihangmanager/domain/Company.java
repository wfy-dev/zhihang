package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Data
@TableName("companies")
@Schema(description = "企业实体")
public class Company {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "企业ID")
    private Long companyId;
    
    @Schema(description = "企业名称")
    private String name;
    
    @Schema(description = "统一社会信用代码")
    private String creditCode;
    
    @Schema(description = "企业Logo URL")
    private String logoUrl;
    
    @Schema(description = "行业类型")
    private String industry;
    
    @Schema(description = "企业规模")
    private String size;
    
    @Schema(description = "所在城市")
    private String city;
    
    @Schema(description = "详细地址")
    private String address;
    
    @Schema(description = "企业简介")
    private String description;
    
    @Schema(description = "认证状态", allowableValues = {"pending", "approved", "rejected"})
    private String authStatus;
    
    @Schema(description = "企业信用分")
    private Integer creditScore;
    
    @Schema(description = "删除时间（软删除）")
    private Date deletedAt;
    
    @Schema(description = "创建时间")
    private Date createdAt;
    
    @Schema(description = "更新时间")
    private Date updatedAt;
}
