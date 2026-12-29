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
@Schema(description = "岗位监管VO")
public class JobRegulateVO {
    
    @Schema(description = "岗位ID")
    private Long jobId;
    
    @Schema(description = "岗位名称")
    private String jobTitle;
    
    @Schema(description = "企业ID")
    private Long companyId;
    
    @Schema(description = "企业名称")
    private String companyName;
    
    @Schema(description = "统一社会信用代码")
    private String creditCode;
    
    @Schema(description = "岗位类别")
    private String category;
    
    @Schema(description = "所在城市")
    private String city;
    
    @Schema(description = "最低薪资")
    private Integer salaryMin;
    
    @Schema(description = "最高薪资")
    private Integer salaryMax;
    
    @Schema(description = "薪资类型", allowableValues = {"month", "year", "day", "hour"})
    private String salaryType;
    
    @Schema(description = "经验要求")
    private String experienceRequired;
    
    @Schema(description = "学历要求")
    private String educationRequired;
    
    @Schema(description = "岗位状态", allowableValues = {"active", "closed", "banned", "expired"})
    private String status;
    
    @Schema(description = "被举报次数")
    private Long complaintCount;
    
    @Schema(description = "发布时间")
    private Date publishTime;
    
    @Schema(description = "创建时间")
    private Date createdAt;
}
