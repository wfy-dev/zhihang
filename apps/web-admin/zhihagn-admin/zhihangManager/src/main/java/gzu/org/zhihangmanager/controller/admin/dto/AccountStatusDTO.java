package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

@Schema(description = "【功能2】账号风控状态修改请求 - 冻结/解封/注销")
@Data
public class AccountStatusDTO {
    @Schema(description = "用户ID", requiredMode = io.swagger.v3.oas.annotations.media.Schema.RequiredMode.REQUIRED, example = "123")
    private Long userId;
    
    @Schema(
        description = "【功能2.2/2.3/2.4】目标状态",
        requiredMode = io.swagger.v3.oas.annotations.media.Schema.RequiredMode.REQUIRED,
        allowableValues = {"active", "frozen", "banned"},
        example = "frozen"
    )
    private String status;
    
    @Schema(
        description = "【功能2.2】冻结天数（仅当 status='frozen' 时有效，必须为正整数）",
        example = "7",
        minimum = "1"
    )
    private Integer freezeDays;
}
