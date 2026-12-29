package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.EmploymentRecord1;
import gzu.org.zhihangmanager.service.EmploymentRecord1Service;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/**
 * 外部数据管理控制器 - 就业人员基础台账
 */
@Tag(name = "外部数据管理", description = "就业台账数据导入与管理")
@RestController
@RequestMapping("/api/admin/external-data/record1")
@RequiredArgsConstructor
public class EmploymentRecord1Controller {

    private final EmploymentRecord1Service record1Service;

    @Operation(summary = "导入CSV文件")
    @PostMapping("/import")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD1_IMPORT + "')")
    public Result<Map<String, Object>> importData(@RequestParam("file") MultipartFile file) {
        Map<String, Object> result = record1Service.importData(file);
        if ((Boolean) result.get("success")) {
            return Result.success(result);
        } else {
            return Result.error(500, (String) result.get("message"));
        }
    }

    @Operation(summary = "分页查询")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD1_LIST + "')")
    public Result<Page<EmploymentRecord1>> getPage(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Integer labourForceFlag,
            @RequestParam(required = false) Integer employedFlag) {
        Page<EmploymentRecord1> page = record1Service.getPage(pageNum, pageSize, keyword, labourForceFlag, employedFlag);
        return Result.success(page);
    }

    @Operation(summary = "匹配系统用户")
    @PostMapping("/match-users")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD1_MATCH + "')")
    public Result<Map<String, Object>> matchUsers() {
        Map<String, Object> result = record1Service.matchUsers();
        if ((Boolean) result.get("success")) {
            return Result.success(result);
        } else {
            return Result.error(500, (String) result.get("message"));
        }
    }
}
