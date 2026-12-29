package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.EssenceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ExperienceQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.RejectDTO;
import gzu.org.zhihangmanager.domain.InterviewExperience;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.ExperienceAuditService;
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
 * 面经社区合规审核控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/experience")
@RequiredArgsConstructor
@Tag(name = "面经社区合规审核", description = "审见面经合规性、精华置顶、下架管理等")
public class ExperienceAuditController {

    private final ExperienceAuditService experienceAuditService;

    @Operation(summary = "分页查询面经列表", description = "支持按状态、企业、职位类别、关键词筛选")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:experience:audit')")
    public Result<Page<InterviewExperience>> getExperienceList(@Valid ExperienceQueryDTO queryDTO) {
        try {
            Page<InterviewExperience> page = experienceAuditService.getExperienceList(queryDTO);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询面经列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取面经详情", description = "根据面经ID获取详细信息，包含审核历史")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:experience:audit')")
    public Result<InterviewExperience> getExperienceDetail(
            @Parameter(description = "面经ID") @PathVariable Long id) {
        try {
            InterviewExperience experience = experienceAuditService.getExperienceById(id);
            return Result.success(experience);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取面经详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "审核通过面经", description = "将待审核的面经设置为已通过状态")
    @PostMapping("/{id}/approve")
    @PreAuthorize("hasAuthority('sys:experience:action')")
    public Result<Void> approveExperience(
            @Parameter(description = "面经ID") @PathVariable Long id) {
        try {
            Long operatorId = getCurrentUserId();
            experienceAuditService.approveExperience(id, operatorId);
            return Result.successMsg("审核通过");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("审核通过失败", e);
            return Result.error(500, "审核失败：" + e.getMessage());
        }
    }

    @Operation(summary = "拒绝面经", description = "拒绝待审核的面经，需填写拒绝原因并通知用户")
    @PostMapping("/{id}/reject")
    @PreAuthorize("hasAuthority('sys:experience:action')")
    public Result<Void> rejectExperience(
            @Parameter(description = "面经ID") @PathVariable Long id,
            @Valid @RequestBody RejectDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            experienceAuditService.rejectExperience(id, dto.getReason(), operatorId);
            return Result.successMsg("已拒绝该面经");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("拒绝面经失败", e);
            return Result.error(500, "拒绝失败：" + e.getMessage());
        }
    }

    @Operation(summary = "下架面经", description = "下架已通过的面经（软删除），用户将无法查看")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:experience:action')")
    public Result<Void> deleteExperience(
            @Parameter(description = "面经ID") @PathVariable Long id) {
        try {
            experienceAuditService.deleteExperience(id);
            return Result.successMsg("面经已下架");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("下架面经失败", e);
            return Result.error(500, "下架失败：" + e.getMessage());
        }
    }

    @Operation(summary = "设置精华置顶", description = "将优质面经设置为精华置顶，可设置置顶时长和推荐语")
    @PostMapping("/{id}/essence")
    @PreAuthorize("hasAuthority('sys:experience:action')")
    public Result<Void> setEssence(
            @Parameter(description = "面经ID") @PathVariable Long id,
            @Valid @RequestBody EssenceDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            experienceAuditService.setEssence(id, dto, operatorId);
            return Result.successMsg("已设置为精华置顶");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("设置精华置顶失败", e);
            return Result.error(500, "设置失败：" + e.getMessage());
        }
    }

    @Operation(summary = "取消精华置顶", description = "取消面经的精华置顶状态")
    @DeleteMapping("/{id}/essence")
    @PreAuthorize("hasAuthority('sys:experience:action')")
    public Result<Void> cancelEssence(
            @Parameter(description = "面经ID") @PathVariable Long id) {
        try {
            experienceAuditService.cancelEssence(id);
            return Result.successMsg("已取消精华置顶");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("取消精华置顶失败", e);
            return Result.error(500, "取消失败：" + e.getMessage());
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
