package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 运维人员VO
 */
@Data
@Schema(description = "运维人员信息")
public class OpsPersonnelVO {
    
    @Schema(description = "用户ID")
    private Long userId;
    
    @Schema(description = "真实姓名")
    private String realName;
    
    @Schema(description = "手机号")
    private String phone;
    
    @Schema(description = "邮箱")
    private String email;
    
    @Schema(description = "角色")
    private String role;
}
