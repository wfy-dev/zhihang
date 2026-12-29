package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.EmploymentRecord2;
import gzu.org.zhihangmanager.service.EmploymentRecord2Service;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/**
 * 外部数据管理控制器 - 就业人员详细服务台账
 */
@Tag(name = "外部数据管理", description = "就业台账数据导入与管理")
@RestController
@RequestMapping("/api/admin/external-data/record2")
@RequiredArgsConstructor
public class EmploymentRecord2Controller {

    private final EmploymentRecord2Service record2Service;

    @Operation(summary = "导入CSV文件")
    @PostMapping("/import")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD2_IMPORT + "')")
    public Result<Map<String, Object>> importData(@RequestParam("file") MultipartFile file) {
        Map<String, Object> result = record2Service.importData(file);
        if ((Boolean) result.get("success")) {
            return Result.success(result);
        } else {
            return Result.error(500, (String) result.get("message"));
        }
    }

    @Operation(summary = "分页查询")
    @GetMapping("/list")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD2_LIST + "')")
    public Result<Page<EmploymentRecord2>> getPage(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Integer djsyIs,
            @RequestParam(required = false) Integer urbanHardObtEmptIs) {
        Page<EmploymentRecord2> page = record2Service.getPage(pageNum, pageSize, keyword, djsyIs, urbanHardObtEmptIs);
        return Result.success(page);
    }

    @Operation(summary = "匹配系统用户")
    @PostMapping("/match-users")
    @PreAuthorize("hasAuthority('" + gzu.org.zhihangmanager.common.PermissionCodeConstants.SYS_EXTERNAL_RECORD2_MATCH + "')")
    public Result<Map<String, Object>> matchUsers() {
        Map<String, Object> result = record2Service.matchUsers();
        if ((Boolean) result.get("success")) {
            return Result.success(result);
        } else {
            return Result.error(500, (String) result.get("message"));
        }
    }
}
