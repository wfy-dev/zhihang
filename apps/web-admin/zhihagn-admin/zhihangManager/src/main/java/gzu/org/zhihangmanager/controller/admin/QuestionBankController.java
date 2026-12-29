package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.BatchDeleteDTO;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionDTO;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionQueryDTO;
import gzu.org.zhihangmanager.domain.QuestionBank;
import gzu.org.zhihangmanager.service.QuestionBankService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 公共面试题库控制器
 */
@Slf4j
@RestController
@RequestMapping("/api/admin/question")
@RequiredArgsConstructor
@Tag(name = "公共面试题库管理", description = "AI面试官底座-题库维护的标准CRUD")
public class QuestionBankController {

    private final QuestionBankService questionBankService;

    @Operation(summary = "分页查询题目列表", description = "支持按分类、难度、关键词筛选，返回题目及指标快照")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('sys:question:bank')")
    public Result<Page<QuestionBank>> getQuestionList(@Valid QuestionQueryDTO queryDTO) {
        try {
            Page<QuestionBank> page = questionBankService.getQuestionList(queryDTO);
            return Result.success(page);
        } catch (Exception e) {
            log.error("查询题目列表失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取题目详情", description = "根据题目ID获取详细信息")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:question:bank')")
    public Result<QuestionBank> getQuestionDetail(
            @Parameter(description = "题目ID") @PathVariable Long id) {
        try {
            QuestionBank question = questionBankService.getQuestionById(id);
            return Result.success(question);
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("获取题目详情失败", e);
            return Result.error(500, "查询失败：" + e.getMessage());
        }
    }

    @Operation(summary = "新增题目", description = "添加新的面试题目到题库")
    @PostMapping
    @PreAuthorize("hasAuthority('sys:question:action')")
    public Result<Void> addQuestion(@Valid @RequestBody QuestionDTO dto) {
        try {
            questionBankService.addQuestion(dto);
            return Result.successMsg("新增成功");
        } catch (Exception e) {
            log.error("新增题目失败", e);
            return Result.error(500, "新增失败：" + e.getMessage());
        }
    }

    @Operation(summary = "更新题目", description = "修改现有题目的内容")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:question:action')")
    public Result<Void> updateQuestion(
            @Parameter(description = "题目ID") @PathVariable Long id,
            @Valid @RequestBody QuestionDTO dto) {
        try {
            questionBankService.updateQuestion(id, dto);
            return Result.successMsg("更新成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("更新题目失败", e);
            return Result.error(500, "更新失败：" + e.getMessage());
        }
    }

    @Operation(summary = "删除题目", description = "从题库中删除指定题目")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('sys:question:action')")
    public Result<Void> deleteQuestion(
            @Parameter(description = "题目ID") @PathVariable Long id) {
        try {
            questionBankService.deleteQuestion(id);
            return Result.successMsg("删除成功");
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        } catch (Exception e) {
            log.error("删除题目失败", e);
            return Result.error(500, "删除失败：" + e.getMessage());
        }
    }

    @Operation(summary = "批量删除题目", description = "一次性删除多个题目")
    @DeleteMapping("/batch")
    @PreAuthorize("hasAuthority('sys:question:action')")
    public Result<Void> batchDeleteQuestions(@Valid @RequestBody BatchDeleteDTO dto) {
        try {
            questionBankService.batchDeleteQuestions(dto.getIds());
            return Result.successMsg("批量删除成功");
        } catch (Exception e) {
            log.error("批量删除题目失败", e);
            return Result.error(500, "批量删除失败：" + e.getMessage());
        }
    }

    @Operation(summary = "获取所有分类", description = "获取题库中所有的题目分类列表")
    @GetMapping("/categories")
    @PreAuthorize("hasAuthority('sys:question:bank')")
    public Result<List<String>> getCategories() {
        try {
            List<String> categories = questionBankService.getAllCategories();
            return Result.success(categories);
        } catch (Exception e) {
            log.error("获取分类列表失败", e);
            return Result.error(500, "获取分类失败：" + e.getMessage());
        }
    }
}
