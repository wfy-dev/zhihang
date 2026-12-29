package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.annotation.RateLimit;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.AlertQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.AlertResolveDTO;
import gzu.org.zhihangmanager.controller.admin.dto.BlockUserDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.MarketMonitorService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

/**
 * 市场监控 / 风控控制器
 * 
 * ============================================================
 *  提供三大核心能力：
 *  1. 预警大盘实时轮询 —— 支撑前端 Dashboard 数据展示
 *  2. 一键断流封杀 —— 封号 + 踢下线 + 状态闭环 + 审计留痕
 *  3. 误报解除 / 忽略预警 —— 清除 Redis 软限制
 * ============================================================
 */
@Tag(name = "市场监控与风控", description = "预警大盘、一键断流封杀、误报解除等功能")
@RestController
@RequestMapping("/api/admin/market")
public class MarketMonitorController {

    @Autowired
    private MarketMonitorService marketMonitorService;

    // ════════════════════════════════════════════════════════════
    //  接口一：预警大盘实时轮询
    // ════════════════════════════════════════════════════════════
    @Operation(
            summary = "【接口一】预警大盘实时轮询",
            description = "按 created_at 倒序分页返回 alerts 数据。\n"
                    + "支持按 level（P0/P1/P2/P3）、source（RateLimiter/behavior_monitor/…）、"
                    + "status（active/acknowledged/resolved）筛选。\n"
                    + "前端每 10 秒轮询一次，首屏无筛选条件的查询结果会缓存在 Redis 中 15 秒。\n"
                    + "兼容新版 'sys:market:monitor' 与旧版 'sys:market:menu' 权限。"
    )
    @PostMapping("/alerts")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<Page<AlertVO>> getAlertList(@RequestBody AlertQueryDTO queryDTO) {
        Page<AlertVO> page = marketMonitorService.getAlertList(queryDTO);
        return Result.success(page);
    }

    @Operation(
            summary = "招聘广场监管统计",
            description = "返回招聘风险预警、今日处置、活跃高危账号/IP 等监管指标。"
    )
    @GetMapping("/statistics")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<Map<String, Object>> getStatistics() {
        return Result.success(marketMonitorService.getStatistics());
    }

    // ════════════════════════════════════════════════════════════
    //  接口二：一键断流与封杀（ 核心高危联动接口）
    // ════════════════════════════════════════════════════════════
    @Operation(
            summary = "【接口二】一键断流与封杀",
            description = "核心高危联动接口。处理前端点击【一键断流】的雷霆操作。\n\n"
                    + "原子事务包含 4 个动作：\n"
                    + "1. 封号：UPDATE users SET status = 'frozen' WHERE user_id IN (...)\n"
                    + "2. 踢下线：通过 JWT / Redis 黑名单机制强制用户退出登录\n"
                    + "3. 状态闭环：将关联的 alerts 更新为 status = 'resolved'\n"
                    + "4. 审计留痕：向 operation_logs 写入 action='block_spam_user'\n\n"
                    + "兼容新版 'sys:market:monitor' 与旧版 'sys:market:menu' 权限。"
    )
    @PostMapping("/block")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<Void> blockUsers(@RequestBody BlockUserDTO blockDTO, HttpServletRequest request) {
        Long operatorId = getCurrentUserId();
        String operatorIp = getClientIp(request);
        marketMonitorService.blockUsers(blockDTO, operatorId, operatorIp);
        return Result.success();
    }

    // ════════════════════════════════════════════════════════════
    //  接口三：误报解除 / 忽略预警
    // ════════════════════════════════════════════════════════════
    @Operation(
            summary = "【接口三】误报解除 / 忽略预警",
            description = "应对某些大企业 HR 正常的高频合法操作。\n\n"
                    + "1. 将 alert 状态更新为 acknowledged（已确认忽略）或 resolved（已解决）\n"
                    + "2. 如果 clearSoftBan=true，清除该用户的 Redis 限流计数器与软限制黑名单\n\n"
                    + "兼容新版 'sys:market:monitor' 与旧版 'sys:market:menu' 权限。"
    )
    @PostMapping("/alert/resolve")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<Void> resolveAlert(@RequestBody AlertResolveDTO resolveDTO) {
        Long handlerId = getCurrentUserId();
        marketMonitorService.resolveAlert(resolveDTO, handlerId);
        return Result.success();
    }

    // ════════════════════════════════════════════════════════════
    //  接口四：获取预警详情（证据链展示）
    // ════════════════════════════════════════════════════════════
    @Operation(
            summary = "【接口四】获取预警详情",
            description = "点击【查看详情】时调用，返回完整的预警信息、证据链数据、关联用户信息等。\n"
                    + "用于前端抽屉组件展示详细的违规证据和处理建议。\n"
                    + "兼容新版 'sys:market:monitor' 与旧版 'sys:market:menu' 权限。"
    )
    @GetMapping("/alert/{alertId}")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<AlertVO> getAlertDetail(
            @Parameter(description = "预警ID", required = true) @PathVariable Long alertId) {
        AlertVO detail = marketMonitorService.getAlertDetail(alertId);
        return Result.success(detail);
    }

    // ════════════════════════════════════════════════════════════
    //  示例受保护接口（演示 @RateLimit 注解用法）
    // ════════════════════════════════════════════════════════════
    @Operation(
            summary = "【示例】高危岗位发布接口（演示限流注解）",
            description = "在实际项目中，/api/job/publish 等接口上打 @RateLimit(count=50, time=60)，\n"
                    + "标识 60 秒内最多 50 次请求。触发阈值后自动拦截并写入 P0 告警。"
    )
    @PostMapping("/demo/rate-limited")
    @RateLimit(count = 50, time = 60, description = "高危岗位发布接口")
    @PreAuthorize("hasAnyAuthority('sys:market:monitor','sys:market:menu')")
    public Result<String> demoRateLimitedEndpoint() {
        return Result.success("请求通过限流检查");
    }

    // ============================================================
    //  工具方法
    // ============================================================

    /**
     * 从 SecurityContext 获取当前登录用户 ID
     */
    private Long getCurrentUserId() {
        Object principal = SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        if (principal instanceof SysUser sysUser) {
            return sysUser.getUserId();
        }
        throw new RuntimeException("无法获取当前登录用户信息");
    }

    /**
     * 获取客户端真实 IP
     */
    private String getClientIp(HttpServletRequest request) {
        String ip = request.getHeader("X-Forwarded-For");
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("X-Real-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getRemoteAddr();
        }
        return ip;
    }
}
