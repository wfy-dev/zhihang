
package gzu.org.zhihangmanager.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;
import java.util.List;

@Schema(description = "菜单节点对象")
@Data
public class MenuVO {
    @Schema(description = "菜单ID", example = "1")
    private Integer permId;
    
    @Schema(description = "菜单名称", example = "系统仪表盘")
    private String permName;  // 菜单名称，如 "求职者列表"
    
    @Schema(description = "权限标识/路由路径", example = "sys:dashboard:view")
    private String permCode;  // 权限标识/路由路径，如 "sys:user:seeker:list"
    
    @Schema(description = "父节点ID，顶级菜单为0", example = "0")
    private Integer parentId; // 父节点ID
    
    @Schema(description = "类型：menu(菜单) 或 button(按钮)", example = "menu")
    private String type;      // 类型：menu 或 button
    
    @Schema(description = "排序号，数值越小越靠前", example = "1")
    private Integer sortOrder;// 排序号
    
    // 核心：用来存放子菜单的集合
    @Schema(description = "子菜单列表（递归结构）")
    private List<MenuVO> children;
}
