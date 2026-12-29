package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Schema(description = "企业查询条件DTO")
@Data
public class CompanyQueryDTO {
    
    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页条数", example = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "企业名称（模糊搜索）", example = "腾讯")
    private String companyName;
    
    @Schema(description = "统一社会信用代码", example = "91440300MA5D1234XX")
    private String creditCode;
    
    @Schema(description = "行业类型", example = "互联网")
    private String industry;
    
    @Schema(description = "审核状态", allowableValues = {"pending", "approved", "rejected"}, example = "pending")
    private String authStatus;
}
