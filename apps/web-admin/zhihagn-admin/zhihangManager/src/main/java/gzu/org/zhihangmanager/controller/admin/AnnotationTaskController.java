package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.AnnotationTaskQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CreateTaskDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ReassignTaskDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AnnotationTaskVO;
import gzu.org.zhihangmanager.domain.HrProfile;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.HrProfileMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.AnnotationTaskService;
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

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * 标注任务管理控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/ai/annotation/task")
@RequiredArgsConstructor
@Tag(name = "标注任务管理", description = "AI智能体调控中心-标注任务管理")
public class AnnotationTaskController {
    
    private final AnnotationTaskService annotationTaskService;
    private final SysUserMapper userMapper;
    private final HrProfileMapper hrProfileMapper;
    
    @Operation(summary = "获取标注任务列表", description = "分页查询标注任务列表，支持按HR和状态筛选")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<Page<AnnotationTaskVO>> getTaskList(@Valid AnnotationTaskQueryDTO queryDTO) {
        try {
            Page<AnnotationTaskVO> page = annotationTaskService.getTaskList(
                queryDTO.getPageNum(),
                queryDTO.getPageSize(),
                queryDTO.getHrId(),
                queryDTO.getStatus()
            );
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询标注任务列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取标注任务详情", description = "根据任务ID获取标注任务的详细信息")
    @GetMapping("/detail/{taskId}")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<AnnotationTaskVO> getTaskDetail(
            @Parameter(description = "任务ID", required = true) @PathVariable Long taskId) {
        try {
            AnnotationTaskVO vo = annotationTaskService.getTaskDetail(taskId);
            return Result.success(vo);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取标注任务详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "重新指派标注任务", description = "将标注任务重新指派给其他HR")
    @PostMapping("/reassign")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<Void> reassignTask(@Valid @RequestBody ReassignTaskDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            annotationTaskService.reassignTask(dto, operatorId);
            return Result.successMsg("重新指派成功");
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("重新指派标注任务失败", e);
            return Result.error(500, "操作失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "创建标注任务", description = "创建新的标注任务并指派给指定HR")
    @PostMapping("/create")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<Long> createTask(@Valid @RequestBody CreateTaskDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            Long taskId = annotationTaskService.createTask(dto, operatorId);
            return Result.success(taskId);
        } catch (IllegalArgumentException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("创建标注任务失败", e);
            return Result.error(500, "创建失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取HR用户列表", description = "获取可用于指派任务的HR用户列表")
    @GetMapping("/hr-list")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<List<Map<String, Object>>> getHrList() {
        try {
            // 查询所有激活状态的HR用户
            LambdaQueryWrapper<SysUser> userWrapper = new LambdaQueryWrapper<>();
            userWrapper.eq(SysUser::getStatus, 1) // 1表示激活状态
                    .orderByAsc(SysUser::getUsername);
            
            List<SysUser> users = userMapper.selectList(userWrapper);
            
            // 过滤出有HR档案的用户
            List<Map<String, Object>> hrList = users.stream()
                .filter(user -> {
                    LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
                    hrWrapper.eq(HrProfile::getUserId, user.getUserId());
                    return hrProfileMapper.selectCount(hrWrapper) > 0;
                })
                .map(user -> {
                    Map<String, Object> hrMap = new HashMap<>();
                    hrMap.put("userId", user.getUserId());
                    hrMap.put("username", user.getUsername());
                    hrMap.put("realName", user.getRealName() != null ? user.getRealName() : user.getUsername());
                    return hrMap;
                })
                .collect(Collectors.toList());
            
            return Result.success(hrList);
        } catch (Exception e) {
            log.error("获取HR用户列表失败", e);
            return Result.error(500, "获取HR列表失败：" + e.getMessage());
        }
    }
    
    @Operation(summary = "获取待标注的QA列表", description = "根据会话ID获取该会话的所有问答记录，用于标注")
    @GetMapping("/pending/list")
    @PreAuthorize("hasAuthority('sys:ai:annotation')")
    public Result<List<Map<String, Object>>> getPendingAnnotations(
            @Parameter(description = "会话ID", required = true) @RequestParam Long sessionId) {
        try {
            // 这里需要实现获取QA记录的逻辑
            // 暂时返回空列表，后续需要添加Service层方法
            return Result.success(new java.util.ArrayList<>());
        } catch (Exception e) {
            log.error("获取待标注QA列表失败", e);
            return Result.error(500, "获取QA列表失败：" + e.getMessage());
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
