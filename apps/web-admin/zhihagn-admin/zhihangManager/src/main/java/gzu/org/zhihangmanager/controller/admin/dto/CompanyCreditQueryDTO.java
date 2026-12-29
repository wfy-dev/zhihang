package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Data
@Schema(description = "企业信用分页查询参数")
public class CompanyCreditQueryDTO {
    
    @Schema(description = "页码", example = "1", defaultValue = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页大小", example = "10", defaultValue = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "企业名称（模糊搜索）", example = "腾讯")
    private String companyName;
    
    @Schema(description = "统一社会信用代码", example = "91440300MA5DXXXX")
    private String creditCode;
    
    @Schema(description = "信用分最小值", example = "60")
    private Integer minCreditScore;
    
    @Schema(description = "信用分最大值", example = "100")
    private Integer maxCreditScore;
    
    @Schema(description = "排序字段", allowableValues = {"credit_score", "complaint_count"}, example = "credit_score", defaultValue = "credit_score")
    private String sortBy = "credit_score";
    
    @Schema(description = "排序方向", allowableValues = {"asc", "desc"}, example = "asc", defaultValue = "asc")
    private String sortOrder = "asc";
}
