package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.SysRole;
import gzu.org.zhihangmanager.service.RoleService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * 角色管理控制器
 */
@Tag(name = "角色管理", description = "系统角色的增删改查及权限配置")
@RestController
@RequestMapping("/api/admin/system/roles")
@RequiredArgsConstructor
public class RoleController {

    private final RoleService roleService;

    @Operation(summary = "分页查询角色列表")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:role:view')")
    public Result<Page<SysRole>> getRoleList(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize,
            @RequestParam(required = false) String roleName) {
        Page<SysRole> page = roleService.getRoleList(pageNum, pageSize, roleName);
        return Result.success(page);
    }

    @Operation(summary = "获取所有角色列表(不分页)")
    @GetMapping("/all")
    public Result<List<SysRole>> getAllRoles() {
        List<SysRole> roles = roleService.getAllRoles();
        return Result.success(roles);
    }

    @Operation(summary = "获取角色详情")
    @GetMapping("/{roleId}")
    @PreAuthorize("hasAuthority('sys:role:view')")
    public Result<SysRole> getRoleById(@PathVariable Long roleId) {
        SysRole role = roleService.getRoleById(roleId);
        return Result.success(role);
    }

    @Operation(summary = "新增角色")
    @PostMapping
    @PreAuthorize("hasAuthority('sys:role:add')")
    public Result<Void> addRole(@RequestBody SysRole role) {
        roleService.addRole(role);
        return Result.successMsg("角色创建成功");
    }

    @Operation(summary = "更新角色")
    @PutMapping("/{roleId}")
    @PreAuthorize("hasAuthority('sys:role:edit')")
    public Result<Void> updateRole(@PathVariable Long roleId, @RequestBody SysRole role) {
        roleService.updateRole(roleId, role);
        return Result.successMsg("角色更新成功");
    }

    @Operation(summary = "删除角色")
    @DeleteMapping("/{roleId}")
    @PreAuthorize("hasAuthority('sys:role:delete')")
    public Result<Void> deleteRole(@PathVariable Long roleId) {
        roleService.deleteRole(roleId);
        return Result.successMsg("角色删除成功");
    }

    @Operation(summary = "获取权限树")
    @GetMapping("/permissions/tree")
    @PreAuthorize("hasAuthority('sys:role:permission')")
    public Result<List<Map<String, Object>>> getPermissionTree() {
        List<Map<String, Object>> tree = roleService.getPermissionTree();
        return Result.success(tree);
    }

    @Operation(summary = "获取角色权限")
    @GetMapping("/{roleId}/permissions")
    @PreAuthorize("hasAuthority('sys:role:permission')")
    public Result<List<Long>> getRolePermissions(@PathVariable Long roleId) {
        List<Long> permIds = roleService.getRolePermissions(roleId);
        return Result.success(permIds);
    }

    @Operation(summary = "保存角色权限")
    @PostMapping("/{roleId}/permissions")
    @PreAuthorize("hasAuthority('sys:role:permission')")
    public Result<Void> saveRolePermissions(
            @PathVariable Long roleId,
            @RequestBody Map<String, List<Long>> params) {
        List<Long> permIds = params.get("permIds");
        roleService.saveRolePermissions(roleId, permIds);
        return Result.successMsg("权限配置成功");
    }

    @Operation(summary = "获取用户角色")
    @GetMapping("/user/{userId}")
    public Result<List<SysRole>> getUserRoles(@PathVariable Long userId) {
        List<SysRole> roles = roleService.getUserRoles(userId);
        return Result.success(roles);
    }

    @Operation(summary = "分配用户角色")
    @PostMapping("/user/{userId}/assign")
    @PreAuthorize("hasAuthority('sys:user:role')")
    public Result<Void> assignUserRoles(
            @PathVariable Long userId,
            @RequestBody Map<String, List<Long>> params) {
        List<Long> roleIds = params.get("roleIds");
        roleService.assignUserRoles(userId, roleIds);
        return Result.successMsg("角色分配成功");
    }
}
