package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.GrayRatioAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ModelRollbackDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingScheduleDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingTriggerDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ModelVersionVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingScheduleVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingTaskVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.ModelControlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

/**
 * 模型训练与算法灰度控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/model")
@RequiredArgsConstructor
@Tag(name = "模型训练与算法灰度", description = "AI智能体调控中心-模型版本管理")
public class ModelControlController {
    
    private final ModelControlService modelControlService;
    
    @Operation(summary = "查询模型版本列表", description = "分页查询指定类型的模型版本及指标快照")
    @GetMapping("/versions/list")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<Page<ModelVersionVO>> getModelVersions(
            @RequestParam(required = false) String modelName,
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize
    ) {
        try {
            Page<ModelVersionVO> page = modelControlService.getModelVersions(modelName, pageNum, pageSize);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询模型版本列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "调整灰度流量比例", description = "动态调整模型的灰度流量百分比（0-100%）")
    @PostMapping("/gray-ratio/adjust")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<String> adjustGrayRatio(@Valid @RequestBody GrayRatioAdjustDTO dto) {
        try {
            modelControlService.adjustGrayRatio(dto);
            return Result.success("灰度流量调整成功");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("调整灰度流量失败", e);
            return Result.error(500, "调整失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "一键回滚模型", description = "紧急回滚线上问题模型到稳定版本")
    @PostMapping("/rollback")
    @PreAuthorize("hasAuthority('sys:model:deploy')")
    public Result<String> rollbackModel(@Valid @RequestBody ModelRollbackDTO dto) {
        try {
            modelControlService.rollbackModel(dto);
            return Result.success("模型回滚成功");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("模型回滚失败", e);
            return Result.error(500, "回滚失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "手动触发模型训练", description = "管理员手动触发指定模型的训练任务")
    @PostMapping("/train/trigger")
    @PreAuthorize("hasAuthority('sys:model:deploy')")
    public Result<Long> triggerManualTraining(@Valid @RequestBody TrainingTriggerDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            Long taskId = modelControlService.triggerManualTraining(dto, operatorId);
            return Result.success(taskId);
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("触发模型训练失败", e);
            return Result.error(500, "训练失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "查询训练任务历史", description = "分页查询模型训练任务历史记录")
    @GetMapping("/train/history")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<Page<TrainingTaskVO>> getTrainingHistory(
            @Parameter(description = "模型名称") @RequestParam(required = false) String modelName,
            @Parameter(description = "任务状态") @RequestParam(required = false) String status,
            @Parameter(description = "页码") @RequestParam(defaultValue = "1") Integer pageNum,
            @Parameter(description = "每页条数") @RequestParam(defaultValue = "20") Integer pageSize
    ) {
        try {
            Page<TrainingTaskVO> page = modelControlService.getTrainingHistory(modelName, status, pageNum, pageSize);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询训练任务历史失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取训练任务详情", description = "查看单个训练任务的详细信息")
    @GetMapping("/train/detail/{taskId}")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<TrainingTaskVO> getTrainingTaskDetail(@PathVariable Long taskId) {
        try {
            TrainingTaskVO vo = modelControlService.getTrainingTaskDetail(taskId);
            return Result.success(vo);
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("获取训练任务详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "取消训练任务", description = "取消正在执行或等待中的训练任务")
    @PostMapping("/train/cancel/{taskId}")
    @PreAuthorize("hasAuthority('sys:model:deploy')")
    public Result<String> cancelTrainingTask(@PathVariable Long taskId) {
        try {
            modelControlService.cancelTrainingTask(taskId);
            return Result.success("训练任务已取消");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("取消训练任务失败", e);
            return Result.error(500, "操作失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取训练调度配置列表", description = "分页查询定时训练任务配置")
    @GetMapping("/train/schedule/list")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<Page<TrainingScheduleVO>> getTrainingSchedules(
            @Parameter(description = "模型名称") @RequestParam(required = false) String modelName,
            @Parameter(description = "页码") @RequestParam(defaultValue = "1") Integer pageNum,
            @Parameter(description = "每页条数") @RequestParam(defaultValue = "20") Integer pageSize
    ) {
        try {
            Page<TrainingScheduleVO> page = modelControlService.getTrainingSchedules(modelName, pageNum, pageSize);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询训练调度配置失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "保存训练调度配置", description = "创建或更新定时训练任务配置")
    @PostMapping("/train/schedule/save")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<String> saveTrainingSchedule(@Valid @RequestBody TrainingScheduleDTO dto) {
        try {
            modelControlService.saveOrUpdateTrainingSchedule(dto);
            return Result.success("调度配置保存成功");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("保存训练调度配置失败", e);
            return Result.error(500, "保存失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "启用/禁用训练调度", description = "切换定时训练任务的启用状态")
    @PostMapping("/train/schedule/toggle")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<String> toggleTrainingSchedule(
            @Parameter(description = "调度ID") @RequestParam Long scheduleId,
            @Parameter(description = "是否启用") @RequestParam Boolean isActive
    ) {
        try {
            modelControlService.toggleTrainingSchedule(scheduleId, isActive);
            return Result.success(isActive ? "调度已启用" : "调度已禁用");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("切换调度状态失败", e);
            return Result.error(500, "操作失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "删除训练调度配置", description = "删除指定的定时训练任务配置")
    @DeleteMapping("/train/schedule/delete/{scheduleId}")
    @PreAuthorize("hasAuthority('sys:model:control')")
    public Result<String> deleteTrainingSchedule(@PathVariable Long scheduleId) {
        try {
            modelControlService.deleteTrainingSchedule(scheduleId);
            return Result.success("调度配置已删除");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("删除训练调度配置失败", e);
            return Result.error(500, "删除失败：" + e.getMessage());
        }
    }
    
    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof SysUser) {
            return ((SysUser) authentication.getPrincipal()).getUserId();
        }
        throw new RuntimeException("未获取到当前用户信息");
    }
}
