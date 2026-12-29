package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.BatchPushDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.SchedulePublishDTO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.domain.SystemAnnouncement;
import gzu.org.zhihangmanager.service.NewsPublishService;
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
 * 行业动态与资讯发布控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/news")
@RequiredArgsConstructor
@Tag(name = "行业动态与资讯发布", description = "平台运营自媒体窗口，编辑发布行业动态、招聘会通知等")
public class NewsPublishController {

    private final NewsPublishService newsPublishService;

    @Operation(summary = "分页查询资讯列表", description = "支持按分类、状态、关键词筛选")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Page<SystemAnnouncement>> getNewsList(@Valid NewsQueryDTO queryDTO) {
        try {
            Page<SystemAnnouncement> page = newsPublishService.getNewsList(queryDTO);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询资讯列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取资讯详情", description = "根据资讯ID获取详细信息")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<SystemAnnouncement> getNewsDetail(
            @Parameter(description = "资讯ID") @PathVariable Long id) {
        try {
            SystemAnnouncement announcement = newsPublishService.getNewsById(id);
            return Result.success(announcement);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取资讯详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "新增资讯", description = "创建新的行业资讯，默认为草稿状态")
    @PostMapping
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> addNews(@Valid @RequestBody NewsDTO dto) {
        try {
            Long publisherId = getCurrentUserId();
            newsPublishService.addNews(dto, publisherId);
            return Result.successMsg("保存成功");
        } catch (Exception e) {
            log.error("新增资讯失败", e);
            return Result.error(500, "保存失败：" + e.getMessage());
        }
    }

    @Operation(summary = "更新资讯", description = "修改现有资讯内容（已发布的资讯需先下架才能编辑）")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> updateNews(
            @Parameter(description = "资讯ID") @PathVariable Long id,
            @Valid @RequestBody NewsDTO dto) {
        try {
            newsPublishService.updateNews(id, dto);
            return Result.successMsg("更新成功");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("更新资讯失败", e);
            return Result.error(500, "更新失败：" + e.getMessage());
        }
    }

    @Operation(summary = "删除资讯", description = "永久删除资讯（不可恢复）")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> deleteNews(
            @Parameter(description = "资讯ID") @PathVariable Long id) {
        try {
            newsPublishService.deleteNews(id);
            return Result.successMsg("删除成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("删除资讯失败", e);
            return Result.error(500, "删除失败：" + e.getMessage());
        }
    }

    @Operation(summary = "立即发布资讯", description = "将草稿或待发布的资讯立即发布并推送给目标用户")
    @PostMapping("/{id}/publish")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> publishNews(
            @Parameter(description = "资讯ID") @PathVariable Long id) {
        try {
            Long operatorId = getCurrentUserId();
            newsPublishService.publishNews(id, operatorId);
            return Result.successMsg("发布成功");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("发布资讯失败", e);
            return Result.error(500, "发布失败：" + e.getMessage());
        }
    }

    @Operation(summary = "定时发布资讯", description = "设置资讯在指定时间自动发布")
    @PostMapping("/{id}/schedule")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> schedulePublish(
            @Parameter(description = "资讯ID") @PathVariable Long id,
            @Valid @RequestBody SchedulePublishDTO dto) {
        try {
            Long operatorId = getCurrentUserId();
            newsPublishService.schedulePublish(id, dto.getPublishTime(), operatorId);
            return Result.successMsg("定时发布设置成功");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("设置定时发布失败", e);
            return Result.error(500, "设置失败：" + e.getMessage());
        }
    }

    @Operation(summary = "下架资讯", description = "将已发布的资讯下架，用户将无法查看")
    @PostMapping("/{id}/offline")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> offlineNews(
            @Parameter(description = "资讯ID") @PathVariable Long id) {
        try {
            newsPublishService.offlineNews(id);
            return Result.successMsg("下架成功");
        } catch (IllegalArgumentException | IllegalStateException e) {
            return Result.error(400, e.getMessage());
        } catch (Exception e) {
            log.error("下架资讯失败", e);
            return Result.error(500, "下架失败：" + e.getMessage());
        }
    }

    @Operation(summary = "批量推送至求职者", description = "将已发布的资讯批量推送至所有求职者的仪表盘首页")
    @PostMapping("/batch-push")
    @PreAuthorize("hasAuthority('sys:news:publish')")
    public Result<Void> batchPushToSeekers(@Valid @RequestBody BatchPushDTO dto) {
        try {
            newsPublishService.batchPushToSeekers(dto.getIds());
            return Result.successMsg("批量推送成功");
        } catch (Exception e) {
            log.error("批量推送失败", e);
            return Result.error(500, "推送失败：" + e.getMessage());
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
