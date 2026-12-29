package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.AssignMicroCourseDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.StudentWeaknessVO;
import gzu.org.zhihangmanager.domain.LearningResource;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.ResourceManagementService;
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

import java.util.List;

/**
 * 微课与岗位知识图谱控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/resource")
@RequiredArgsConstructor
@Tag(name = "微课与岗位知识图谱", description = "产教融合落地页面：学生能力软肋分析与微课批量分发")
public class ResourceManagementController {

    private final ResourceManagementService resourceManagementService;

    @Operation(summary = "分页查询资源列表", description = "支持按类型、难度、标签、关键词筛选")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:resource:mgr')")
    public Result<Page<LearningResource>> getResourceList(@Valid ResourceQueryDTO queryDTO) {
        try {
            Page<LearningResource> page = resourceManagementService.getResourceList(queryDTO);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询资源列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取资源详情", description = "根据资源ID获取详细信息")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:resource:mgr')")
    public Result<LearningResource> getResourceDetail(
            @Parameter(description = "资源ID") @PathVariable Long id) {
        try {
            LearningResource resource = resourceManagementService.getResourceById(id);
            return Result.success(resource);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取资源详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "新增微课资源", description = "创建新的学习资源（视频/图文/项目等）")
    @PostMapping
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> addResource(@Valid @RequestBody ResourceDTO dto) {
        try {
            resourceManagementService.addResource(dto);
            return Result.successMsg("新增成功");
        } catch (Exception e) {
            log.error("新增资源失败", e);
            return Result.error(500, "新增失败：" + e.getMessage());
        }
    }

    @Operation(summary = "更新微课资源", description = "修改现有资源信息")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> updateResource(
            @Parameter(description = "资源ID") @PathVariable Long id,
            @Valid @RequestBody ResourceDTO dto) {
        try {
            resourceManagementService.updateResource(id, dto);
            return Result.successMsg("更新成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("更新资源失败", e);
            return Result.error(500, "更新失败：" + e.getMessage());
        }
    }

    @Operation(summary = "删除微课资源", description = "永久删除资源（不可恢复）")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> deleteResource(
            @Parameter(description = "资源ID") @PathVariable Long id) {
        try {
            resourceManagementService.deleteResource(id);
            return Result.successMsg("删除成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("删除资源失败", e);
            return Result.error(500, "删除失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取学生能力软肋分析", description = "按高校/专业分组展示学生群体的能力薄弱环节")
    @GetMapping("/student-weakness")
    @PreAuthorize("hasAuthority('sys:resource:mgr')")
    public Result<List<StudentWeaknessVO>> getStudentWeakness() {
        try {
            List<StudentWeaknessVO> weaknessList = resourceManagementService.getStudentWeakness();
            return Result.success(weaknessList);
        } catch (Exception e) {
            log.error("获取学生能力软肋数据失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "批量分配微课任务", description = "将选中的微课资源批量分配至指定学生群体的待办学习任务中")
    @PostMapping("/assign")
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> assignMicroCourses(@Valid @RequestBody AssignMicroCourseDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            resourceManagementService.assignMicroCourses(dto, operatorId);
            return Result.successMsg("分配成功");
        } catch (Exception e) {
            log.error("批量分配失败", e);
            return Result.error(500, "分配失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取所有技能标签", description = "返回系统中所有可用的技能标签列表")
    @GetMapping("/tags")
    @PreAuthorize("hasAuthority('sys:resource:mgr')")
    public Result<List<String>> getTags() {
        try {
            List<String> tags = resourceManagementService.getAllTags();
            return Result.success(tags);
        } catch (Exception e) {
            log.error("获取标签列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "批量更新资源推荐顺序", description = "拖拽排序后调用此接口，按新顺序传入资源ID列表")
    @PostMapping("/sort-order/batch")
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> batchUpdateSortOrder(@RequestBody List<Long> resourceIds) {
        try {
            Long operatorId = getCurrentUserId();
            resourceManagementService.batchUpdateSortOrder(resourceIds, operatorId);
            return Result.successMsg("排序更新成功");
        } catch (Exception e) {
            log.error("批量更新排序失败", e);
            return Result.error(500, "更新失败：" + e.getMessage());
        }
    }

    @Operation(summary = "更新单个资源推荐顺序", description = "设置指定资源的推荐顺序值")
    @PutMapping("/{id}/sort-order")
    @PreAuthorize("hasAuthority('sys:resource:action')")
    public Result<Void> updateResourceSortOrder(
            @Parameter(description = "资源ID") @PathVariable Long id,
            @Parameter(description = "推荐顺序值") @RequestParam Integer sortOrder) {
        try {
            Long operatorId = getCurrentUserId();
            resourceManagementService.updateResourceSortOrder(id, sortOrder, operatorId);
            return Result.successMsg("排序更新成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("更新排序失败", e);
            return Result.error(500, "更新失败：" + e.getMessage());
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
