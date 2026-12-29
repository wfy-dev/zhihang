package gzu.org.zhihangmanager.service;

import gzu.org.zhihangmanager.mapper.PermissionMapper;
import gzu.org.zhihangmanager.vo.MenuVO;
import gzu.org.zhihangmanager.vo.UserRouterVO;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class SysMenuService {

    @Autowired
    private PermissionMapper permissionMapper;

    public UserRouterVO getUserRouters(Long userId) {
        // 1. 查出当前用户拥有的所有权限（包括菜单和按钮）
        List<MenuVO> allPerms = permissionMapper.selectPermissionsByUserId(userId);

        // 2. 提取出所有的“按钮”权限标识 (type = 'button')
        List<String> buttonPerms = allPerms.stream()
                .filter(p -> "button".equals(p.getType()))
                .map(MenuVO::getPermCode)
                .collect(Collectors.toList());

        // 3. 提取出所有的“菜单” (type = 'menu')，并准备组装成树
        List<MenuVO> menuList = allPerms.stream()
                .filter(p -> "menu".equals(p.getType()))
                .collect(Collectors.toList());

        // 4. 调用递归方法，组装菜单树 (假设顶级菜单的 parentId 为 0)
        List<MenuVO> menuTree = buildTree(menuList, 0);

        // 5. 封装结果并返回
        UserRouterVO result = new UserRouterVO();
        result.setMenus(menuTree);
        result.setButtonPerms(buttonPerms);
        return result;
    }

    /**
     * 递归组装树形结构
     * @param flatMenus 扁平的菜单列表
     * @param parentId 当前递归的父节点ID
     */
    private List<MenuVO> buildTree(List<MenuVO> flatMenus, Integer parentId) {
        return flatMenus.stream()
                // 找出当前父节点下的所有直接子节点
                .filter(menu -> menu.getParentId().equals(parentId))
                // 对每一个子节点，继续向下找它的子节点（递归）
                .peek(menu -> menu.setChildren(buildTree(flatMenus, menu.getPermId())))
                .collect(Collectors.toList());
    }
}
