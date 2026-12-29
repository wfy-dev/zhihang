package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.SysRole;

import java.util.List;
import java.util.Map;

public interface RoleService {
    Page<SysRole> getRoleList(Integer pageNum, Integer pageSize, String roleName);
    List<SysRole> getAllRoles();
    SysRole getRoleById(Long roleId);
    void addRole(SysRole role);
    void updateRole(Long roleId, SysRole role);
    void deleteRole(Long roleId);
    List<Map<String, Object>> getPermissionTree();
    List<Long> getRolePermissions(Long roleId);
    void saveRolePermissions(Long roleId, List<Long> permIds);
    List<SysRole> getUserRoles(Long userId);
    void assignUserRoles(Long userId, List<Long> roleIds);
}
