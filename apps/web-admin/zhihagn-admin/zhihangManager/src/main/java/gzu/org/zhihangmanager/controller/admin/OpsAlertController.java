package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.*;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;
import gzu.org.zhihangmanager.controller.admin.vo.BackupVO;
import gzu.org.zhihangmanager.controller.admin.vo.OpsPersonnelVO;
import gzu.org.zhihangmanager.controller.admin.vo.ServiceMetricsVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.domain.BackupRestoreTest;
import gzu.org.zhihangmanager.domain.BackupTestSchedule;
import gzu.org.zhihangmanager.service.BackupRestoreTestService;
import gzu.org.zhihangmanager.service.OpsAlertService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * 运维告警管理控制器
 */
@Tag(name = "运维告警管理", description = "服务状态监控、分级告警、数据灾备等接口")
@RestController
@RequestMapping("/api/admin/ops")
@RequiredArgsConstructor
public class OpsAlertController {
    
    private final OpsAlertService opsAlertService;
    private final BackupRestoreTestService backupRestoreTestService;
    
    @Operation(
        summary = "分页查询告警列表",
        description = "支持按级别(P0-P3)、状态、来源、服务名称等多条件筛选。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/alerts/list")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Page<AlertVO>> getAlertList(@Valid @RequestBody AlertQueryDTO queryDTO) {
        Page<AlertVO> result = opsAlertService.getAlertList(queryDTO);
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取告警详情",
        description = "根据告警ID获取详细信息。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/alerts/{alertId}")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<AlertVO> getAlertDetail(
            @Parameter(description = "告警ID", required = true) @PathVariable Long alertId) {
        AlertVO result = opsAlertService.getAlertDetail(alertId);
        return Result.success(result);
    }
    
    @Operation(
        summary = "确认告警(开始处理)",
        description = "将告警状态从'待处理'变更为'处理中'。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/alerts/{alertId}/acknowledge")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> acknowledgeAlert(
            @Parameter(description = "告警ID", required = true) @PathVariable Long alertId) {
        Long operatorId = getCurrentUserId();
        opsAlertService.acknowledgeAlert(alertId, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "指派告警给运维人员",
        description = "将告警指派给指定的运维人员处理。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/alerts/assign")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> assignAlert(@Valid @RequestBody AlertAssignDTO assignDTO) {
        Long operatorId = getCurrentUserId();
        opsAlertService.assignAlert(assignDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "解决告警",
        description = "标记告警为已解决状态，并填写处理备注。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/alerts/resolve")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> resolveAlert(@Valid @RequestBody AlertResolveDTO resolveDTO) {
        Long operatorId = getCurrentUserId();
        opsAlertService.resolveAlert(resolveDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "批量处理告警",
        description = "批量确认或解决多个告警。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/alerts/batch-process")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> batchProcessAlerts(@Valid @RequestBody BatchProcessAlertsDTO batchDTO) {
        Long operatorId = getCurrentUserId();
        opsAlertService.batchProcessAlerts(batchDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "获取微服务指标列表",
        description = "获取各微服务的最新性能指标(CPU、内存、QPS等)。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/metrics/list")
    @PreAuthorize("hasAnyAuthority('sys:ops:alert','sys:ops:health','sys:ops:menu')")
    public Result<List<ServiceMetricsVO>> getServiceMetrics(
            @RequestParam(required = false) String serviceName,
            @RequestParam(defaultValue = "1h") String timeRange) {
        List<ServiceMetricsVO> result = opsAlertService.getServiceMetrics(serviceName, timeRange);
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取微服务指标趋势",
        description = "获取指定服务在时间范围内的指标变化趋势。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/metrics/trend")
    @PreAuthorize("hasAnyAuthority('sys:ops:alert','sys:ops:health','sys:ops:menu')")
    public Result<Map<String, Object>> getServiceMetricsTrend(
            @RequestParam String serviceName,
            @RequestParam String metricType,
            @RequestParam(defaultValue = "1h") String timeRange) {
        Map<String, Object> result = opsAlertService.getServiceMetricsTrend(serviceName, metricType, timeRange);
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取服务健康状态概览",
        description = "快速获取所有服务的健康状态(healthy/degraded/unhealthy)。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/metrics/health-overview")
    @PreAuthorize("hasAnyAuthority('sys:ops:alert','sys:ops:health','sys:ops:menu')")
    public Result<List<ServiceMetricsVO>> getServiceHealthOverview() {
        List<ServiceMetricsVO> result = opsAlertService.getServiceHealthOverview();
        return Result.success(result);
    }
    
    @Operation(
        summary = "分页查询备份列表",
        description = "支持按备份类型、存储类型、状态筛选。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backups/list")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Page<BackupVO>> getBackupList(@Valid @RequestBody BackupQueryDTO queryDTO) {
        Page<BackupVO> result = opsAlertService.getBackupList(queryDTO);
        return Result.success(result);
    }
    
    @Operation(
        summary = "创建备份任务",
        description = "立即执行一次数据备份任务(全量/增量、热备/冷备)。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backups/create")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> createBackup(@Valid @RequestBody CreateBackupDTO createDTO) {
        Long operatorId = getCurrentUserId();
        opsAlertService.createBackup(createDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "恢复备份",
        description = "从指定备份点恢复数据(危险操作,需二次确认)。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backups/restore")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> restoreBackup(@Valid @RequestBody RestoreBackupDTO restoreDTO) {
        Long operatorId = getCurrentUserId();
        opsAlertService.restoreBackup(restoreDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "删除备份",
        description = "删除指定的备份记录。需要 'sys:ops:alert' 权限。"
    )
    @DeleteMapping("/backups/{backupId}")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> deleteBackup(
            @Parameter(description = "备份ID", required = true) @PathVariable Long backupId) {
        opsAlertService.deleteBackup(backupId);
        return Result.success();
    }
    
    @Operation(
        summary = "获取备份统计信息",
        description = "获取备份总数、热备/冷备数量、总存储量等统计信息。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/backups/statistics")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Map<String, Object>> getBackupStatistics() {
        Map<String, Object> result = opsAlertService.getBackupStatistics();
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取运维人员列表",
        description = "获取所有具有运维角色的用户列表(用于告警指派)。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/personnel")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<List<OpsPersonnelVO>> getOpsPersonnel() {
        List<OpsPersonnelVO> result = opsAlertService.getOpsPersonnel();
        return Result.success(result);
    }
    
    // ==================== 备份恢复测试相关接口 ====================
    
    @Operation(
        summary = "分页查询备份恢复测试列表",
        description = "支持按测试类型、状态、完整性检查等条件筛选。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backup-tests/list")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<com.baomidou.mybatisplus.extension.plugins.pagination.Page<BackupRestoreTest>> getBackupTestList(
            @Valid @RequestBody gzu.org.zhihangmanager.controller.admin.dto.BackupTestQueryDTO queryDTO) {
        com.baomidou.mybatisplus.extension.plugins.pagination.Page<BackupRestoreTest> result = 
                backupRestoreTestService.getTestList(queryDTO);
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取备份恢复测试详情",
        description = "根据测试ID获取详细信息，包含测试报告。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/backup-tests/{testId}")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<BackupRestoreTest> getBackupTestDetail(
            @Parameter(description = "测试ID", required = true) @PathVariable Long testId) {
        BackupRestoreTest result = backupRestoreTestService.getTestDetail(testId);
        return Result.success(result);
    }
    
    @Operation(
        summary = "手动触发备份恢复测试",
        description = "立即对指定备份执行恢复测试。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backup-tests/trigger")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Long> triggerManualTest(
            @Parameter(description = "备份ID", required = true) @RequestParam Long backupId) {
        Long operatorId = getCurrentUserId();
        Long testId = backupRestoreTestService.triggerManualTest(backupId, operatorId);
        return Result.success(testId);
    }
    
    @Operation(
        summary = "取消备份恢复测试",
        description = "取消尚未执行的测试任务。需要 'sys:ops:alert' 权限。"
    )
    @PostMapping("/backup-tests/{testId}/cancel")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> cancelBackupTest(
            @Parameter(description = "测试ID", required = true) @PathVariable Long testId) {
        backupRestoreTestService.cancelTest(testId);
        return Result.success();
    }
    
    @Operation(
        summary = "获取备份恢复测试统计",
        description = "获取测试总数、成功率、完整性检查通过率等统计信息。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/backup-tests/statistics")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Map<String, Object>> getBackupTestStatistics() {
        Map<String, Object> result = backupRestoreTestService.getTestStatistics();
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取调度配置列表",
        description = "获取所有定时测试调度配置。需要 'sys:ops:alert' 权限。"
    )
    @GetMapping("/backup-test-schedules")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<List<BackupTestSchedule>> getBackupTestSchedules() {
        List<BackupTestSchedule> result = backupRestoreTestService.getScheduleList();
        return Result.success(result);
    }
    
    @Operation(
        summary = "更新调度配置",
        description = "修改定时测试调度的Cron表达式等配置。需要 'sys:ops:alert' 权限。"
    )
    @PutMapping("/backup-test-schedules")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> updateBackupTestSchedule(@Valid @RequestBody BackupTestSchedule schedule) {
        backupRestoreTestService.updateSchedule(schedule);
        return Result.success();
    }
    
    @Operation(
        summary = "启用/禁用调度配置",
        description = "切换定时测试调度的启用状态。需要 'sys:ops:alert' 权限。"
    )
    @PutMapping("/backup-test-schedules/{scheduleId}/toggle")
    @PreAuthorize("hasAuthority('sys:ops:alert')")
    public Result<Void> toggleBackupTestSchedule(
            @Parameter(description = "调度ID", required = true) @PathVariable Long scheduleId,
            @Parameter(description = "是否启用", required = true) @RequestParam Boolean isActive) {
        backupRestoreTestService.toggleSchedule(scheduleId, isActive);
        return Result.success();
    }
    
    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        SysUser currentUser = (SysUser) authentication.getPrincipal();
        return currentUser.getUserId();
    }
}
