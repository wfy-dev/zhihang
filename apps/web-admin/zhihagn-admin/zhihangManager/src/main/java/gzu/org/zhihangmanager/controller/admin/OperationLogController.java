package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.OperationLogQueryDTO;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.service.OperationLogService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;

/**
 * 操作日志审计控制器
 */
@Tag(name = "操作日志审计", description = "全量操作日志查询、导出等接口")
@RestController
@RequestMapping("/api/admin/ops/logs")
@RequiredArgsConstructor
public class OperationLogController {
    
    private final OperationLogService operationLogService;
    
    @Operation(
        summary = "分页查询操作日志列表",
        description = "支持多条件检索：操作人、操作类型、所属模块、目标对象、执行结果、IP地址、时间范围等。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public Result<Page<OperationLog>> getOperationLogList(OperationLogQueryDTO queryDTO) {
        Page<OperationLog> result = operationLogService.getOperationLogList(queryDTO);
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取操作日志详情",
        description = "根据日志ID获取详细信息,包括请求参数和响应数据的JSON格式。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping("/{logId}")
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public Result<OperationLog> getOperationLogDetail(
            @Parameter(description = "日志ID", required = true) @PathVariable Long logId) {
        OperationLog result = operationLogService.getOperationLogById(logId);
        return Result.success(result);
    }
    
    @Operation(
        summary = "导出操作日志(Excel)",
        description = "根据筛选条件导出操作日志为Excel文件。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping("/export")
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public ResponseEntity<byte[]> exportOperationLogs(OperationLogQueryDTO queryDTO) {
        byte[] excelData = operationLogService.exportOperationLogs(queryDTO);
        
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_OCTET_STREAM);
        headers.setContentDispositionFormData("attachment", 
            "operation_logs_" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss")) + ".xlsx");
        headers.setCacheControl("must-revalidate, post-check=0, pre-check=0");
        
        return new ResponseEntity<>(excelData, headers, HttpStatus.OK);
    }
    
    @Operation(
        summary = "获取所有操作类型列表",
        description = "返回系统中定义的所有操作类型(如调整企业信用分、冻结账号等)。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping("/types")
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public Result<List<Map<String, String>>> getOperationTypes() {
        List<Map<String, String>> result = operationLogService.getOperationTypes();
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取所有模块列表",
        description = "返回系统中定义的所有模块(如企业管理、求职者管理等)。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping("/modules")
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public Result<List<Map<String, String>>> getModules() {
        List<Map<String, String>> result = operationLogService.getModules();
        return Result.success(result);
    }
    
    @Operation(
        summary = "获取指定目标的操作日志列表",
        description = "根据目标类型（如 user, company, job）和目标ID查询相关的操作日志。用于查看某个用户、企业或岗位的完整操作历史。需要 'sys:ops:audit' 权限。"
    )
    @GetMapping("/target/{targetType}/{targetId}")
    @PreAuthorize("hasAnyAuthority('sys:ops:audit','sys:ops:menu','sys:ops:alert')")
    public Result<List<OperationLog>> getLogsByTarget(
            @Parameter(description = "目标类型", required = true, example = "user") 
            @PathVariable String targetType,
            @Parameter(description = "目标ID", required = true, example = "305") 
            @PathVariable Long targetId) {
        List<OperationLog> result = operationLogService.getLogsByTarget(targetType, targetId);
        return Result.success(result);
    }
}
