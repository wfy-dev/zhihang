package gzu.org.zhihangmanager.controller.admin.vo;

import com.alibaba.excel.annotation.ExcelProperty;
import lombok.Data;

/**
 * 企业信息Excel导出VO
 */
@Data
public class CompanyExportVO {

    @ExcelProperty(value = "企业名称", index = 0)
    private String companyName;

    @ExcelProperty(value = "统一社会信用代码", index = 1)
    private String creditCode;

    @ExcelProperty(value = "行业", index = 2)
    private String industry;

    @ExcelProperty(value = "企业规模", index = 3)
    private String size;

    @ExcelProperty(value = "所在城市", index = 4)
    private String city;

    @ExcelProperty(value = "认证状态", index = 5)
    private String authStatus;

    @ExcelProperty(value = "信用分数", index = 6)
    private Integer creditScore;

    @ExcelProperty(value = "申请时间", index = 7)
    private String createdAt;
}
