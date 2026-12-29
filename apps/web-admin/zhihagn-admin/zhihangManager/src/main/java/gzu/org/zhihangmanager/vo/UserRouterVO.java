
package gzu.org.zhihangmanager.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;
import java.util.List;

// 统一包装类，同时返回菜单树和按钮权限列表
@Schema(description = "用户路由信息响应对象")
@Data
public class UserRouterVO {
    @Schema(description = "菜单树列表，用于前端动态挂载路由和生成侧边栏导航")
    private List<MenuVO> menus;       // 给 Vue-Router 生成侧边栏用的菜单树
    
    @Schema(description = "按钮权限标识列表，用于前端 v-auth 指令控制按钮显示/隐藏")
    private List<String> buttonPerms; // 给 v-auth 指令用的按钮权限数组
}
