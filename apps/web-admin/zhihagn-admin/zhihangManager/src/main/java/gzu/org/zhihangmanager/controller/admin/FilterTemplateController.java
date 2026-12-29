package gzu.org.zhihangmanager.controller.admin;

import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.FilterTemplate;
import gzu.org.zhihangmanager.service.FilterTemplateService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 筛选模板控制器
 */
@Tag(name = "筛选模板管理", description = "外部数据智能筛选条件模板管理")
@RestController
@RequestMapping("/api/admin/filter-templates")
@RequiredArgsConstructor
public class FilterTemplateController {

    private final FilterTemplateService filterTemplateService;

    @Operation(summary = "保存筛选模板")
    @PostMapping
    public Result<Long> saveTemplate(@RequestBody FilterTemplate template, Authentication authentication) {
        // 从认证信息中获取用户ID
        Long userId = getCurrentUserId(authentication);
        template.setCreatedBy(userId);
        
        Long templateId = filterTemplateService.saveTemplate(template);
        return Result.success(templateId);
    }

    @Operation(summary = "更新筛选模板")
    @PutMapping("/{id}")
    public Result<Void> updateTemplate(@PathVariable Long id, @RequestBody FilterTemplate template) {
        template.setId(id);
        filterTemplateService.updateTemplate(template);
        return Result.success(null);
    }

    @Operation(summary = "删除筛选模板")
    @DeleteMapping("/{id}")
    public Result<Void> deleteTemplate(@PathVariable Long id) {
        filterTemplateService.deleteTemplate(id);
        return Result.success(null);
    }

    @Operation(summary = "获取用户的筛选模板列表")
    @GetMapping
    public Result<List<FilterTemplate>> getUserTemplates(
            @RequestParam(required = false) String dataSource,
            Authentication authentication) {
        Long userId = getCurrentUserId(authentication);
        List<FilterTemplate> templates = filterTemplateService.getUserTemplates(userId, dataSource);
        return Result.success(templates);
    }

    @Operation(summary = "获取模板详情")
    @GetMapping("/{id}")
    public Result<FilterTemplate> getTemplateById(@PathVariable Long id) {
        FilterTemplate template = filterTemplateService.getTemplateById(id);
        return Result.success(template);
    }

    @Operation(summary = "设置默认模板")
    @PostMapping("/{id}/set-default")
    public Result<Void> setDefaultTemplate(
            @PathVariable Long id,
            @RequestParam String dataSource,
            Authentication authentication) {
        Long userId = getCurrentUserId(authentication);
        filterTemplateService.setDefaultTemplate(userId, dataSource, id);
        return Result.success(null);
    }

    @Operation(summary = "应用模板（增加使用次数）")
    @PostMapping("/{id}/apply")
    public Result<Void> applyTemplate(@PathVariable Long id) {
        filterTemplateService.incrementUsageCount(id);
        return Result.success(null);
    }

    /**
     * 从认证信息中获取当前用户ID
     */
    private Long getCurrentUserId(Authentication authentication) {
        // TODO: 根据实际的安全配置实现
        // 这里简化处理，实际应该从JWT或Session中获取
        return 1L;
    }
}
