package gzu.org.zhihangmanager.controller.admin;

import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.service.DashboardService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * 管理工作台控制器
 */
@Tag(name = "管理工作台", description = "提供管理员工作台的统计数据接口")
@RestController
@RequestMapping("/api/admin/dashboard")
@RequiredArgsConstructor
public class DashboardController {
    
    private final DashboardService dashboardService;
    
    @Operation(
        summary = "获取工作台统计数据",
        description = "获取包含核心指标、趋势数据、分布统计等综合工作台数据。兼容新版 'sys:dashboard:view' 与旧版 'sys:dashboard:menu' 权限。"
    )
    @GetMapping("/stats")
    @PreAuthorize("hasAnyAuthority('sys:dashboard:view','sys:dashboard:index','sys:dashboard:menu')")
    public Result<Map<String, Object>> getDashboardStats() {
        Map<String, Object> stats = dashboardService.getDashboardStats();
        return Result.success(stats);
    }
}
