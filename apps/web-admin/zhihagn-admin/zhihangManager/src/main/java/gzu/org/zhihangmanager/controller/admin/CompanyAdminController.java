package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.BatchCompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyDetailVO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyExportVO;
import gzu.org.zhihangmanager.domain.Company;
import gzu.org.zhihangmanager.service.CompanyAdminService;
import gzu.org.zhihangmanager.service.ExcelExportService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

/**
 * 企业资质审核管理控制器
 */
@Tag(name = "企业资质审核管理", description = "企业入驻资质审核、详情查询、分页列表、拉黑下线等功能")
@RestController
@RequestMapping("/api/admin/company")
public class CompanyAdminController {
    
    @Autowired
    private CompanyAdminService companyAdminService;
    
    @Autowired
    private ExcelExportService excelExportService;
    
    @Operation(
        summary = "【接口一】待认证/已认证企业多条件分页列表",
        description = "支撑前端主表格的数据渲染与高级筛选。\n" +
                "1. 接收分页、企业名称、信用代码、行业、以及审核状态（auth_status）参数\n" +
                "2. 执行 companies 表的动态条件查询\n" +
                "3. 返回标准的 Page<Company> 对象（按照申请时间 created_at DESC 倒序排列，确保新申请优先处理）\n" +
                "需要 'sys:company:audit' 权限。"
    )
    @PostMapping("/list")
    @PreAuthorize("hasAuthority('sys:company:audit')")
    public Result<Page<Company>> getCompanyList(@RequestBody CompanyQueryDTO queryDTO) {
        Page<Company> page = companyAdminService.getCompanyList(queryDTO);
        return Result.success(page);
    }
    
    @Operation(
        summary = "【接口二】企业入驻资质深度详情与HR关联信息",
        description = "点击【资质初审】时，获取企业详情、营业执照 URL 以及该企业名下首位申请的 HR 账号信息。\n" +
                "1. 根据 company_id 查询 companies 基础数据\n" +
                "2. 联动查询 hr_profiles 和 users 表，带出该企业关联的 HR 的真实姓名、岗位、手机号等（以便管理员核对是否为虚假 HR 冒充企业入驻）\n" +
                "3. 联动查询 audit_records 表，如果该企业曾经被驳回过，需要带出历史的驳回原因供管理员参考\n" +
                "需要 'sys:company:audit' 权限。"
    )
    @GetMapping("/detail/{companyId}")
    @PreAuthorize("hasAuthority('sys:company:audit')")
    public Result<CompanyDetailVO> getCompanyDetail(
            @Parameter(description = "企业ID", required = true, example = "1")
            @PathVariable Long companyId) {
        CompanyDetailVO detail = companyAdminService.getCompanyDetail(companyId);
        return Result.success(detail);
    }
    
    @Operation(
        summary = "【接口三】企业资质审核一键联动变更（通过/驳回）",
        description = "核心业务接口。处理管理员点击\"通过\"或\"驳回\"后的全链路状态机流转。\n" +
                "【若通过（Approved）】\n" +
                "  - 执行 UPDATE companies SET auth_status = 'approved' WHERE company_id = ?\n" +
                "  - 一键联动激活：根据 company_id 找到该企业名下的所有 HR 账号（hr_profiles.user_id），批量执行 UPDATE users SET status = 'active'\n" +
                "  - 让该企业下属的 HR 瞬间获得登录系统发布岗位的权限\n\n" +
                "【若驳回（Rejected）】\n" +
                "  - 执行 UPDATE companies SET auth_status = 'rejected' WHERE company_id = ?\n" +
                "  - 一键锁定/保持锁定：更新下属 HR 账号 users.status = 'frozen'（或保持 pending 锁定）\n" +
                "  - 流水留痕：向 audit_records 表插入一条新记录：target_type = 'company'，记录审核人 ID、审核动作（reject）以及前端传过来的拒绝原因（reason）\n\n" +
                "安全拦截：挂载 @PreAuthorize(\"hasAuthority('sys:company:audit_action')\")，防止前端越权\n" +
                "强开事务：必须加上 @Transactional(rollbackFor = Exception.class)\n" +
                "需要 'sys:company:audit_action' 高危权限。"
    )
    @PostMapping("/audit")
    @PreAuthorize("hasAuthority('sys:company:audit_action')")
    public Result<Void> auditCompany(@RequestBody CompanyAuditDTO auditDTO) {
        // TODO: 从 SecurityContext 中获取当前登录用户的 ID
        Long auditorId = 1L; // 临时硬编码，实际应从 SecurityContextHolder.getContext().getAuthentication() 获取
        companyAdminService.auditCompany(auditDTO, auditorId);
        return Result.success();
    }
    
    @Operation(
        summary = "【接口四】企业资质重新审核/拉黑下线控制",
        description = "用于后续对已入驻企业进行动态清退（如：企业入驻后发布传销岗位被举报）。\n" +
                "管理员可在后台将已通过的企业强制变更为 rejected，同样利用事务联动将下属所有 HR 封号，并下架该企业发布的所有岗位（UPDATE jobs SET status = 'closed'）。\n" +
                "需要 'sys:company:blacklist' 高危权限。"
    )
    @PostMapping("/blacklist/{companyId}")
    @PreAuthorize("hasAuthority('sys:company:blacklist')")
    public Result<Void> blacklistCompany(
            @Parameter(description = "企业ID", required = true, example = "1")
            @PathVariable Long companyId,
            @Parameter(description = "拉黑/下架原因", required = true, example = "发布违规岗位")
            @RequestParam String reason) {
        // TODO: 从 SecurityContext 中获取当前登录用户的 ID
        Long operatorId = 1L; // 临时硬编码，实际应从 SecurityContextHolder.getContext().getAuthentication() 获取
        companyAdminService.blacklistCompany(companyId, reason, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "【接口五】批量企业资质审核",
        description = "支持一次性审核多个企业申请，提高效率。\n" +
                "管理员可以选择多个待审核企业，统一执行通过或驳回操作。\n" +
                "若选择驳回，需要提供统一的驳回原因。\n" +
                "需要 'sys:company:audit_action' 高危权限。"
    )
    @PostMapping("/batch-audit")
    @PreAuthorize("hasAuthority('sys:company:audit_action')")
    public Result<Void> batchAuditCompany(@Valid @RequestBody gzu.org.zhihangmanager.controller.admin.dto.BatchCompanyAuditDTO batchAuditDTO) {
        // TODO: 从 SecurityContext 中获取当前登录用户的 ID
        Long auditorId = 1L; // 临时硬编码，实际应从 SecurityContextHolder.getContext().getAuthentication() 获取
        companyAdminService.batchAuditCompany(batchAuditDTO, auditorId);
        return Result.success();
    }
    
    @Operation(
        summary = "【接口六】导出企业列表为Excel",
        description = "将当前筛选条件下的企业列表导出为Excel文件。\n" +
                "支持导出全部数据或仅导出选中项。\n" +
                "需要 'sys:company:audit' 权限。"
    )
    @GetMapping("/export")
    @PreAuthorize("hasAuthority('sys:company:audit')")
    public void exportCompanyList(
            @Parameter(description = "企业名称（可选）") @RequestParam(required = false) String companyName,
            @Parameter(description = "认证状态（可选）") @RequestParam(required = false) String authStatus,
            @Parameter(description = "要导出的企业ID列表（为空则导出全部）") @RequestParam(required = false) List<Long> ids,
            HttpServletResponse response) {
        List<CompanyExportVO> exportData;
        
        if (ids != null && !ids.isEmpty()) {
            // 导出指定ID的企业
            exportData = companyAdminService.getCompaniesByIds(ids).stream()
                    .map(this::convertToExportVO)
                    .collect(Collectors.toList());
        } else {
            // 根据筛选条件导出全部
            CompanyQueryDTO queryDTO = new CompanyQueryDTO();
            queryDTO.setCompanyName(companyName);
            queryDTO.setAuthStatus(authStatus);
            queryDTO.setPageNum(1);
            queryDTO.setPageSize(10000); // 设置较大的分页大小以获取所有数据
            
            Page<Company> page = companyAdminService.getCompanyList(queryDTO);
            exportData = page.getRecords().stream()
                    .map(this::convertToExportVO)
                    .collect(Collectors.toList());
        }
        
        excelExportService.exportExcel(response, "企业资质列表", "企业信息", exportData, CompanyExportVO.class);
    }
    
    /**
     * 转换Company为导出VO
     */
    private CompanyExportVO convertToExportVO(Company company) {
        CompanyExportVO vo = new CompanyExportVO();
        vo.setCompanyName(company.getName());
        vo.setCreditCode(company.getCreditCode());
        vo.setIndustry(company.getIndustry());
        vo.setSize(company.getSize());
        vo.setCity(company.getCity());
        vo.setAuthStatus(company.getAuthStatus());
        vo.setCreditScore(company.getCreditScore());
        vo.setCreatedAt(company.getCreatedAt() != null ? company.getCreatedAt().toString() : "");
        return vo;
    }
}
