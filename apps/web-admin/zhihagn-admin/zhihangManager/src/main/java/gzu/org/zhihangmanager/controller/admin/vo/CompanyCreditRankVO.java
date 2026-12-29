package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.Date;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Schema(description = "企业信用排行VO")
public class CompanyCreditRankVO {
    
    @Schema(description = "企业ID")
    private Long companyId;
    
    @Schema(description = "企业名称")
    private String companyName;
    
    @Schema(description = "统一社会信用代码")
    private String creditCode;
    
    @Schema(description = "行业类型")
    private String industry;
    
    @Schema(description = "所在城市")
    private String city;
    
    @Schema(description = "企业规模")
    private String size;
    
    @Schema(description = "信用分")
    private Integer creditScore;
    
    @Schema(description = "已裁决投诉次数")
    private Long resolvedComplaintCount;
    
    @Schema(description = "认证状态")
    private String authStatus;
    
    @Schema(description = "创建时间")
    private Date createdAt;
}
