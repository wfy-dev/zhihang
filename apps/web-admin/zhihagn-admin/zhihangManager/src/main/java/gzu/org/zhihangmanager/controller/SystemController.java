package gzu.org.zhihangmanager.controller;

import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.SysMenuService;
import gzu.org.zhihangmanager.vo.UserRouterVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Map;

@Tag(name = "系统管理模块", description = "提供动态路由菜单、用户信息等系统级接口")
@RestController
@RequestMapping("/api/admin/system")
public class SystemController {

    @Autowired
    private SysMenuService sysMenuService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @Operation(
        summary = "获取当前用户的动态路由菜单",
        description = "根据当前登录用户的角色和权限，返回对应的菜单树（用于前端动态挂载路由）和按钮权限列表（用于控制按钮显示/隐藏）。需要在请求头中携带有效的 JWT Token。"
    )
    @GetMapping("/menus")
    public Result<UserRouterVO> getMenus() {
        // 1. 从 Spring Security 上下文中获取当前登录用户
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        
        // 这里的 SysUser 是你在 UserDetailsService 中返回的实体类
        SysUser currentUser = (SysUser) authentication.getPrincipal();
        Long userId = currentUser.getUserId();

        // 2. 调用 Service 获取路由树和按钮权限
        UserRouterVO userRouterInfo = sysMenuService.getUserRouters(userId);

        // 3. 统一返回格式包装
        return Result.success(userRouterInfo);
    }

    @Operation(
        summary = "【测试】高精权限拦截接口",
        description = "这是一个测试接口，只有拥有 'sys:user:add' 权限的用户（如超级管理员）才能访问。用于验证后端按钮级权限控制是否生效。"
    )
    @GetMapping("/test-high-precision")
    @PreAuthorize("hasAuthority('sys:user:add')")
    public Result<String> testHighPrecisionPermission() {
        return Result.success("恭喜！您拥有 sys:user:add 权限，成功通过了后端高精权限拦截。");
    }

    @Operation(
        summary = "【临时工具】添加企业拉黑权限（无需认证）",
        description = "临时端点：为admin角色添加 sys:company:blacklist 权限。此端点不需要登录认证，执行后请立即删除！"
    )
    @GetMapping("/add-blacklist-permission-public")
    public Result<Map<String, Object>> addBlacklistPermissionPublic() {
        return addBlacklistPermission();
    }

    @Operation(
        summary = "【临时工具】添加岗位审核权限（无需认证）",
        description = "临时端点：为admin角色添加 sys:job:audit 权限。此端点不需要登录认证，执行后请立即删除！"
    )
    @GetMapping("/add-job-audit-permission-public")
    public Result<Map<String, Object>> addJobAuditPermissionPublic() {
        return addPermission("sys:job:audit", "岗位审核", 30);
    }

    @Operation(
        summary = "【临时工具】添加外部数据管理菜单和权限（无需认证）",
        description = "临时端点：为admin角色添加外部数据管理相关的所有菜单和权限。此端点不需要登录认证，执行后请立即删除！"
    )
    @GetMapping("/add-external-data-permission-public")
    public Result<Map<String, Object>> addExternalDataPermissionPublic() {
        return addExternalDataPermissions();
    }

    @Operation(
        summary = "【调试】检查外部数据管理菜单是否存在",
        description = "检查数据库中外部数据管理相关菜单的创建和分配情况"
    )
    @GetMapping("/check-external-menus")
    public Result<Map<String, Object>> checkExternalMenus() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 1. 检查菜单是否存在
            String checkMenuSql = "SELECT perm_id, perm_name, perm_code, parent_id FROM permissions WHERE perm_code LIKE 'sys:external%' ORDER BY perm_id";
            java.util.List<java.util.Map<String, Object>> menus = jdbcTemplate.queryForList(checkMenuSql);
            result.put("menus", menus);
            result.put("menuCount", menus.size());
            
            // 2. 检查是否分配给admin角色
            String checkRoleSql = """
                SELECT p.perm_id, p.perm_name, p.perm_code, rp.role_id 
                FROM permissions p 
                INNER JOIN role_permissions rp ON p.perm_id = rp.perm_id 
                WHERE p.perm_code LIKE 'sys:external%' AND rp.role_id = 1
                ORDER BY p.perm_id
                """;
            java.util.List<java.util.Map<String, Object>> rolePerms = jdbcTemplate.queryForList(checkRoleSql);
            result.put("rolePermissions", rolePerms);
            result.put("rolePermCount", rolePerms.size());
            
            // 3. 检查admin用户能查询到的菜单
            String checkUserSql = """
                SELECT DISTINCT p.perm_id, p.perm_name, p.perm_code, p.parent_id, p.type
                FROM permissions p
                INNER JOIN role_permissions rp ON p.perm_id = rp.perm_id
                INNER JOIN user_roles ur ON rp.role_id = ur.role_id
                WHERE ur.user_id = 1 AND p.perm_code LIKE 'sys:external%'
                ORDER BY p.perm_id
                """;
            java.util.List<java.util.Map<String, Object>> userMenus = jdbcTemplate.queryForList(checkUserSql);
            result.put("userMenus", userMenus);
            result.put("userMenuCount", userMenus.size());
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "查询失败: " + e.getMessage());
        }
    }

    @Operation(
        summary = "【调试】检查employment_record_2表结构",
        description = "查看employment_record_2表的实际字段名"
    )
    @GetMapping("/check-record2-schema")
    public Result<Map<String, Object>> checkRecord2Schema() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 查询表的所有列名
            String schemaSql = """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'employment_record_2'
                ORDER BY ordinal_position
                """;
            java.util.List<java.util.Map<String, Object>> columns = jdbcTemplate.queryForList(schemaSql);
            result.put("columns", columns);
            result.put("columnCount", columns.size());
            
            // 提取所有列名
            java.util.List<String> columnNames = columns.stream()
                .map(col -> (String) col.get("column_name"))
                .collect(java.util.stream.Collectors.toList());
            result.put("columnNames", columnNames);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "查询失败: " + e.getMessage());
        }
    }

    @Operation(
        summary = "【临时工具】添加企业拉黑权限",
        description = "临时端点：为admin角色添加 sys:company:blacklist 权限。执行后请删除此端点。"
    )
    @GetMapping("/add-blacklist-permission")
    public Result<Map<String, Object>> addBlacklistPermission() {
        Map<String, Object> result = new HashMap<>();
        StringBuilder log = new StringBuilder();

        try {
            // 1. 检查权限是否存在，不存在则创建
            log.append("步骤 1: 检查/创建 sys:company:blacklist 权限\n");
            Integer permId = ensurePermissionExists(log);
            log.append("权限ID: ").append(permId).append("\n\n");

            // 2. 获取admin角色的role_id
            log.append("步骤 2: 获取 admin 角色ID\n");
            Integer adminRoleId = getAdminRoleId(log);
            if (adminRoleId == null) {
                log.append("✗ 错误: 无法找到 admin 角色\n");
                result.put("success", false);
                result.put("log", log.toString());
                return Result.error(400, "无法找到 admin 角色");
            }
            log.append("Admin角色ID: ").append(adminRoleId).append("\n\n");

            // 3. 将权限分配给admin角色
            log.append("步骤 3: 分配权限给 admin 角色\n");
            assignPermissionToRole(adminRoleId, permId, log);
            log.append("\n");

            // 4. 验证结果
            log.append("步骤 4: 验证权限配置\n");
            verifyPermission(permId, log, result);

            log.append("\n✅ 权限配置成功！\n");
            log.append("请刷新浏览器页面，现在应该可以看到'拉黑下线'按钮了。\n");

            result.put("success", true);
            result.put("log", log.toString());
            return Result.success(result);

        } catch (Exception e) {
            log.append("\n❌ 发生错误: ").append(e.getMessage()).append("\n");
            result.put("success", false);
            result.put("log", log.toString());
            result.put("error", e.getMessage());
            return Result.error(500, "执行失败: " + e.getMessage());
        }
    }

    /**
     * 确保权限存在，如果不存在则创建
     */
    private Integer ensurePermissionExists(StringBuilder log) {
        String checkSql = "SELECT perm_id FROM permissions WHERE perm_code = 'sys:company:blacklist'";
        try {
            Integer existingPermId = jdbcTemplate.queryForObject(checkSql, Integer.class);
            log.append("✓ 权限已存在\n");
            return existingPermId;
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String insertSql = "INSERT INTO permissions (perm_name, perm_code, parent_id, type, sort_order) " +
                              "VALUES ('企业拉黑下线', 'sys:company:blacklist', 20, 'button', 4) " +
                              "RETURNING perm_id";
            Integer permId = jdbcTemplate.queryForObject(insertSql, Integer.class);
            log.append("✓ 权限创建成功\n");
            return permId;
        }
    }

    /**
     * 获取admin角色的role_id
     */
    private Integer getAdminRoleId(StringBuilder log) {
        String sql1 = "SELECT role_id FROM roles WHERE role_name = 'admin' LIMIT 1";
        try {
            Integer roleId = jdbcTemplate.queryForObject(sql1, Integer.class);
            log.append("✓ 从 roles 表找到 admin 角色\n");
            return roleId;
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String sql2 = "SELECT role_id FROM user_roles WHERE user_id = 1 LIMIT 1";
            try {
                Integer roleId = jdbcTemplate.queryForObject(sql2, Integer.class);
                log.append("✓ 从 user_roles 表找到 user_id=1 的角色\n");
                return roleId;
            } catch (org.springframework.dao.EmptyResultDataAccessException e2) {
                return null;
            }
        }
    }

    /**
     * 将权限分配给角色
     */
    private void assignPermissionToRole(Integer roleId, Integer permId, StringBuilder log) {
        String checkSql = "SELECT 1 FROM role_permissions WHERE role_id = ? AND perm_id = ?";
        try {
            Integer exists = jdbcTemplate.queryForObject(checkSql, Integer.class, roleId, permId);
            log.append("✓ 权限已分配，无需重复操作\n");
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String insertSql = "INSERT INTO role_permissions (role_id, perm_id) VALUES (?, ?)";
            jdbcTemplate.update(insertSql, roleId, permId);
            log.append("✓ 权限分配成功\n");
        }
    }

    /**
     * 验证权限配置
     */
    private void verifyPermission(Integer permId, StringBuilder log, Map<String, Object> result) {
        String sql = "SELECT p.perm_id, p.perm_name, p.perm_code, rp.role_id " +
                    "FROM permissions p " +
                    "LEFT JOIN role_permissions rp ON p.perm_id = rp.perm_id " +
                    "WHERE p.perm_code = 'sys:company:blacklist'";

        java.util.Map<String, Object> row = jdbcTemplate.queryForMap(sql);
        if (row != null) {
            log.append("权限ID:      ").append(row.get("perm_id")).append("\n");
            log.append("权限名称:    ").append(row.get("perm_name")).append("\n");
            log.append("权限代码:    ").append(row.get("perm_code")).append("\n");
            log.append("分配给角色:  ").append(row.get("role_id")).append("\n");
            log.append("\n✅ 权限验证通过！\n");

            result.put("permId", row.get("perm_id"));
            result.put("permName", row.get("perm_name"));
            result.put("permCode", row.get("perm_code"));
            result.put("roleId", row.get("role_id"));
        } else {
            log.append("❌ 权限验证失败\n");
        }
    }

    /**
     * 通用方法：添加权限到admin角色
     */
    private Result<Map<String, Object>> addPermission(String permCode, String permName, Integer parentId) {
        Map<String, Object> result = new HashMap<>();
        StringBuilder log = new StringBuilder();

        try {
            // 1. 检查权限是否存在，不存在则创建
            log.append("步骤 1: 检查/创建 ").append(permCode).append(" 权限\n");
            Integer permId = ensurePermissionExists(log, permCode, permName, parentId);
            log.append("权限ID: ").append(permId).append("\n\n");

            // 2. 获取admin角色的role_id
            log.append("步骤 2: 获取 admin 角色ID\n");
            Integer adminRoleId = getAdminRoleId(log);
            if (adminRoleId == null) {
                log.append("✗ 错误: 无法找到 admin 角色\n");
                result.put("success", false);
                result.put("log", log.toString());
                return Result.error(400, "无法找到 admin 角色");
            }
            log.append("Admin角色ID: ").append(adminRoleId).append("\n\n");

            // 3. 将权限分配给admin角色
            log.append("步骤 3: 分配权限给 admin 角色\n");
            assignPermissionToRole(adminRoleId, permId, log);
            log.append("\n");

            // 4. 验证结果
            log.append("步骤 4: 验证权限配置\n");
            verifyPermission(permId, log, result, permCode);

            log.append("\n✅ 权限配置成功！\n");
            log.append("请刷新浏览器页面，现在应该可以看到相关按钮了。\n");

            result.put("success", true);
            result.put("log", log.toString());
            return Result.success(result);

        } catch (Exception e) {
            log.append("\n❌ 发生错误: ").append(e.getMessage()).append("\n");
            result.put("success", false);
            result.put("log", log.toString());
            result.put("error", e.getMessage());
            return Result.error(500, "执行失败: " + e.getMessage());
        }
    }

    /**
     * 确保权限存在，如果不存在则创建（支持自定义参数）
     */
    private Integer ensurePermissionExists(StringBuilder log, String permCode, String permName, Integer parentId) {
        String checkSql = "SELECT perm_id FROM permissions WHERE perm_code = ?";
        try {
            Integer existingPermId = jdbcTemplate.queryForObject(checkSql, Integer.class, permCode);
            log.append("✓ 权限已存在\n");
            return existingPermId;
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String insertSql = "INSERT INTO permissions (perm_name, perm_code, parent_id, type, sort_order) " +
                              "VALUES (?, ?, ?, 'button', 1) " +
                              "RETURNING perm_id";
            Integer permId = jdbcTemplate.queryForObject(insertSql, Integer.class, permName, permCode, parentId);
            log.append("✓ 权限创建成功\n");
            return permId;
        }
    }

    /**
     * 验证权限配置（支持自定义权限代码）
     */
    private void verifyPermission(Integer permId, StringBuilder log, Map<String, Object> result, String permCode) {
        String sql = "SELECT p.perm_id, p.perm_name, p.perm_code, rp.role_id " +
                    "FROM permissions p " +
                    "LEFT JOIN role_permissions rp ON p.perm_id = rp.perm_id " +
                    "WHERE p.perm_code = ?";

        java.util.Map<String, Object> row = jdbcTemplate.queryForMap(sql, permCode);
        if (row != null) {
            log.append("权限ID:      ").append(row.get("perm_id")).append("\n");
            log.append("权限名称:    ").append(row.get("perm_name")).append("\n");
            log.append("权限代码:    ").append(row.get("perm_code")).append("\n");
            log.append("分配给角色:  ").append(row.get("role_id")).append("\n");
            log.append("\n✅ 权限验证通过！\n");

            result.put("permId", row.get("perm_id"));
            result.put("permName", row.get("perm_name"));
            result.put("permCode", row.get("perm_code"));
            result.put("roleId", row.get("role_id"));
        } else {
            log.append("❌ 权限验证失败\n");
        }
    }

    /**
     * 添加外部数据管理的所有菜单和权限
     */
    private Result<Map<String, Object>> addExternalDataPermissions() {
        Map<String, Object> result = new HashMap<>();
        StringBuilder log = new StringBuilder();

        try {
            // 1. 获取admin角色的role_id
            log.append("步骤 1: 获取 admin 角色ID\n");
            Integer adminRoleId = getAdminRoleId(log);
            if (adminRoleId == null) {
                log.append("✗ 错误: 无法找到 admin 角色\n");
                result.put("success", false);
                result.put("log", log.toString());
                return Result.error(400, "无法找到 admin 角色");
            }
            log.append("Admin角色ID: ").append(adminRoleId).append("\n\n");

            // 2. 创建父级菜单：外部数据管理
            log.append("步骤 2: 创建/检查父级菜单 - 外部数据管理\n");
            Integer parentPermId = ensureMenuExists(log, "外部数据管理", "sys:external:parent", 0, "menu", 10);
            // ⚠️ 关键修复：将父级菜单也分配给admin角色
            assignPermissionToRole(adminRoleId, parentPermId, log);
            log.append("✓ 父级菜单已分配给admin角色\n");
            log.append("父级菜单ID: ").append(parentPermId).append("\n\n");

            // 3. 创建子菜单和按钮权限
            log.append("步骤 3: 创建子菜单和按钮权限\n");
            
            // 数据导入页面
            Integer importPermId = ensureMenuExists(log, "数据导入", "sys:external:import", parentPermId, "menu", 1);
            assignPermissionToRole(adminRoleId, importPermId, log);
            log.append("✓ 数据导入菜单已配置\n\n");

            // Record1列表菜单
            Integer record1ListPermId = ensureMenuExists(log, "基础台账列表", "sys:external:record1", parentPermId, "menu", 2);
            assignPermissionToRole(adminRoleId, record1ListPermId, log);
            log.append("✓ 基础台账列表菜单已配置\n\n");

            // Record1按钮权限
            Integer record1ListBtnId = ensureButtonExists(log, "基础台账查询", "sys:external:record1:list", record1ListPermId);
            assignPermissionToRole(adminRoleId, record1ListBtnId, log);

            Integer record1ImportBtnId = ensureButtonExists(log, "基础台账导入", "sys:external:record1:import", record1ListPermId);
            assignPermissionToRole(adminRoleId, record1ImportBtnId, log);
            
            Integer record1MatchBtnId = ensureButtonExists(log, "基础台账匹配用户", "sys:external:record1:match", record1ListPermId);
            assignPermissionToRole(adminRoleId, record1MatchBtnId, log);
            log.append("✓ 基础台账按钮权限已配置\n\n");

            // Record2列表菜单
            Integer record2ListPermId = ensureMenuExists(log, "详细服务台账列表", "sys:external:record2", parentPermId, "menu", 3);
            assignPermissionToRole(adminRoleId, record2ListPermId, log);
            log.append("✓ 详细服务台账列表菜单已配置\n\n");

            // Record2按钮权限
            Integer record2ListBtnId = ensureButtonExists(log, "详细服务台账查询", "sys:external:record2:list", record2ListPermId);
            assignPermissionToRole(adminRoleId, record2ListBtnId, log);

            Integer record2ImportBtnId = ensureButtonExists(log, "详细服务台账导入", "sys:external:record2:import", record2ListPermId);
            assignPermissionToRole(adminRoleId, record2ImportBtnId, log);
            
            Integer record2MatchBtnId = ensureButtonExists(log, "详细服务台账匹配用户", "sys:external:record2:match", record2ListPermId);
            assignPermissionToRole(adminRoleId, record2MatchBtnId, log);
            log.append("✓ 详细服务台账按钮权限已配置\n\n");

            // 统计仪表盘菜单
            Integer statisticsPermId = ensureMenuExists(log, "数据统计", "sys:external:statistics", parentPermId, "menu", 4);
            assignPermissionToRole(adminRoleId, statisticsPermId, log);
            log.append("✓ 数据统计菜单已配置\n\n");

            // 就业智能体支撑页
            Integer agentPermId = ensureMenuExists(log, "就业智能体支撑", "sys:external:agent", parentPermId, "menu", 5);
            assignPermissionToRole(adminRoleId, agentPermId, log);
            log.append("✓ 就业智能体支撑菜单已配置\n\n");

            log.append("\n✅ 所有外部数据管理权限配置成功！\n");
            log.append("请刷新浏览器页面，现在应该可以看到'外部数据管理'菜单了。\n");

            result.put("success", true);
            result.put("log", log.toString());
            result.put("parentPermId", parentPermId);
            return Result.success(result);

        } catch (Exception e) {
            log.append("\n❌ 发生错误: ").append(e.getMessage()).append("\n");
            result.put("success", false);
            result.put("log", log.toString());
            result.put("error", e.getMessage());
            return Result.error(500, "执行失败: " + e.getMessage());
        }
    }

    /**
     * 确保菜单存在，如果不存在则创建
     */
    private Integer ensureMenuExists(StringBuilder log, String permName, String permCode, Integer parentId, String type, Integer sortOrder) {
        String checkSql = "SELECT perm_id FROM permissions WHERE perm_code = ?";
        try {
            Integer existingPermId = jdbcTemplate.queryForObject(checkSql, Integer.class, permCode);
            log.append("✓ 菜单已存在，ID: ").append(existingPermId);
            return existingPermId;
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String insertSql = "INSERT INTO permissions (perm_name, perm_code, parent_id, type, sort_order) " +
                              "VALUES (?, ?, ?, ?, ?) " +
                              "RETURNING perm_id";
            Integer permId = jdbcTemplate.queryForObject(insertSql, Integer.class, permName, permCode, parentId, type, sortOrder);
            log.append("✓ 菜单创建成功，ID: ").append(permId);
            return permId;
        }
    }

    /**
     * 确保按钮权限存在，如果不存在则创建
     */
    private Integer ensureButtonExists(StringBuilder log, String permName, String permCode, Integer parentId) {
        String checkSql = "SELECT perm_id FROM permissions WHERE perm_code = ?";
        try {
            Integer existingPermId = jdbcTemplate.queryForObject(checkSql, Integer.class, permCode);
            log.append("✓ 按钮权限已存在，ID: ").append(existingPermId).append("\n");
            return existingPermId;
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            String insertSql = "INSERT INTO permissions (perm_name, perm_code, parent_id, type, sort_order) " +
                              "VALUES (?, ?, ?, 'button', 1) " +
                              "RETURNING perm_id";
            Integer permId = jdbcTemplate.queryForObject(insertSql, Integer.class, permName, permCode, parentId);
            log.append("✓ 按钮权限创建成功，ID: ").append(permId).append("\n");
            return permId;
        }
    }
}
