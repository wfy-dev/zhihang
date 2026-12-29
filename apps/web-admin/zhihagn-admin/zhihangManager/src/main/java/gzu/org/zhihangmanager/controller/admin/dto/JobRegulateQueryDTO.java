package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "岗位监管分页查询参数")
public class JobRegulateQueryDTO {
    
    @Schema(description = "页码", example = "1", defaultValue = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页大小", example = "10", defaultValue = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "岗位名称（模糊搜索）", example = "Java工程师")
    private String jobTitle;
    
    @Schema(description = "企业名称（模糊搜索）", example = "腾讯")
    private String companyName;
    
    @Schema(description = "岗位状态", allowableValues = {"active", "closed", "banned", "expired"}, example = "active")
    private String status;
    
    @Schema(description = "薪资最小值", example = "10000")
    private Integer salaryMin;
    
    @Schema(description = "薪资最大值", example = "30000")
    private Integer salaryMax;
    
    @Schema(description = "城市", example = "深圳")
    private String city;
    
    @Schema(description = "排序字段", allowableValues = {"complaint_count", "publish_time"}, example = "complaint_count", defaultValue = "complaint_count")
    private String sortBy = "complaint_count";
    
    @Schema(description = "排序方向", allowableValues = {"asc", "desc"}, example = "desc", defaultValue = "desc")
    private String sortOrder = "desc";
}
