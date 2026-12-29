package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.Permission;
import gzu.org.zhihangmanager.domain.RolePermission;
import gzu.org.zhihangmanager.domain.SysRole;
import gzu.org.zhihangmanager.domain.UserRole;
import gzu.org.zhihangmanager.mapper.PermissionMapper;
import gzu.org.zhihangmanager.mapper.RoleMapper;
import gzu.org.zhihangmanager.mapper.RolePermissionMapper;
import gzu.org.zhihangmanager.mapper.UserRoleMapper;
import gzu.org.zhihangmanager.service.RoleService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RoleServiceImpl implements RoleService {

    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;
    private final RolePermissionMapper rolePermissionMapper;
    private final UserRoleMapper userRoleMapper;

    @Override
    public Page<SysRole> getRoleList(Integer pageNum, Integer pageSize, String roleName) {
        Page<SysRole> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<SysRole> wrapper = new LambdaQueryWrapper<>();
        
        if (roleName != null && !roleName.isEmpty()) {
            wrapper.like(SysRole::getRoleName, roleName);
        }
        
        wrapper.orderByDesc(SysRole::getCreatedAt);
        return roleMapper.selectPage(page, wrapper);
    }

    @Override
    public List<SysRole> getAllRoles() {
        return roleMapper.selectList(null);
    }

    @Override
    public SysRole getRoleById(Long roleId) {
        return roleMapper.selectById(roleId);
    }

    @Override
    @Transactional
    public void addRole(SysRole role) {
        roleMapper.insert(role);
    }

    @Override
    @Transactional
    public void updateRole(Long roleId, SysRole role) {
        role.setRoleId(roleId);
        roleMapper.updateById(role);
    }

    @Override
    @Transactional
    public void deleteRole(Long roleId) {
        // 删除角色
        roleMapper.deleteById(roleId);
        
        // 删除角色权限关联
        LambdaQueryWrapper<RolePermission> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(RolePermission::getRoleId, roleId);
        rolePermissionMapper.delete(wrapper);
        
        // 删除用户角色关联
        LambdaQueryWrapper<UserRole> userRoleWrapper = new LambdaQueryWrapper<>();
        userRoleWrapper.eq(UserRole::getRoleId, roleId);
        userRoleMapper.delete(userRoleWrapper);
    }

    @Override
    public List<Map<String, Object>> getPermissionTree() {
        // 获取所有权限
        List<Permission> allPerms = permissionMapper.selectList(null);
        
        // 构建树形结构
        return buildPermissionTree(allPerms, 0L);
    }

    private List<Map<String, Object>> buildPermissionTree(List<Permission> allPerms, Long parentId) {
        return allPerms.stream()
                .filter(perm -> perm.getParentId().equals(parentId))
                .map(perm -> {
                    Map<String, Object> node = new HashMap<>();
                    node.put("permId", perm.getPermId());
                    node.put("permName", perm.getPermName());
                    node.put("permCode", perm.getPermCode());
                    node.put("type", perm.getType());
                    
                    // 递归构建子节点
                    List<Map<String, Object>> children = buildPermissionTree(allPerms, perm.getPermId());
                    if (!children.isEmpty()) {
                        node.put("children", children);
                    }
                    
                    return node;
                })
                .collect(Collectors.toList());
    }

    @Override
    public List<Long> getRolePermissions(Long roleId) {
        LambdaQueryWrapper<RolePermission> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(RolePermission::getRoleId, roleId);
        List<RolePermission> rolePerms = rolePermissionMapper.selectList(wrapper);
        
        return rolePerms.stream()
                .map(RolePermission::getPermId)
                .collect(Collectors.toList());
    }

    @Override
    @Transactional
    public void saveRolePermissions(Long roleId, List<Long> permIds) {
        // 删除旧权限
        LambdaQueryWrapper<RolePermission> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(RolePermission::getRoleId, roleId);
        rolePermissionMapper.delete(wrapper);
        
        // 插入新权限
        if (permIds != null && !permIds.isEmpty()) {
            List<RolePermission> rolePerms = permIds.stream()
                    .map(permId -> {
                        RolePermission rp = new RolePermission();
                        rp.setRoleId(roleId);
                        rp.setPermId(permId);
                        return rp;
                    })
                    .collect(Collectors.toList());
            
            rolePerms.forEach(rolePermissionMapper::insert);
        }
    }

    @Override
    public List<SysRole> getUserRoles(Long userId) {
        LambdaQueryWrapper<UserRole> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(UserRole::getUserId, userId);
        List<UserRole> userRoles = userRoleMapper.selectList(wrapper);
        
        List<Long> roleIds = userRoles.stream()
                .map(UserRole::getRoleId)
                .collect(Collectors.toList());
        
        if (roleIds.isEmpty()) {
            return Collections.emptyList();
        }
        
        return roleMapper.selectBatchIds(roleIds);
    }

    @Override
    @Transactional
    public void assignUserRoles(Long userId, List<Long> roleIds) {
        // 删除旧角色
        LambdaQueryWrapper<UserRole> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(UserRole::getUserId, userId);
        userRoleMapper.delete(wrapper);
        
        // 插入新角色
        if (roleIds != null && !roleIds.isEmpty()) {
            List<UserRole> userRoles = roleIds.stream()
                    .map(roleId -> {
                        UserRole ur = new UserRole();
                        ur.setUserId(userId);
                        ur.setRoleId(roleId);
                        return ur;
                    })
                    .collect(Collectors.toList());
            
            userRoles.forEach(userRoleMapper::insert);
        }
    }
}
