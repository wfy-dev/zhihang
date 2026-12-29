package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyCreditRankVO;
import gzu.org.zhihangmanager.controller.admin.vo.CreditChangeItemVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.CompanyCreditService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 企业信用管理控制器
 */
@Tag(name = "企业信用管理", description = "企业信用评级、扣分历史、人工干预等接口")
@RestController
@RequestMapping("/api/admin/company-credit")
@RequiredArgsConstructor
public class CompanyCreditController {
    
    private final CompanyCreditService companyCreditService;
    
    @Operation(
        summary = "企业信用评级大盘多条件分页排行",
        description = "支撑前端信用看板主表格的异步渲染，默认按信用分从低到高或被诉次数从多到少倒序排列。\n" +
                "支持企业名称模糊搜索、信用代码精确匹配、信用分区间筛选、动态排序等功能。"
    )
    @GetMapping("/ranking")
    @PreAuthorize("hasAuthority('sys:company:credit')")
    public Result<Page<CompanyCreditRankVO>> getCompanyCreditRanking(@Valid CompanyCreditQueryDTO queryDTO) {
        Page<CompanyCreditRankVO> result = companyCreditService.getCompanyCreditRanking(queryDTO);
        return Result.success(result);
    }
    
    @Operation(
        summary = "企业信用扣分历史与违规明细流",
        description = "为前端抽屉提供时光轴的历史数据，包含客诉裁决记录和管理员手动调分记录。\n" +
                "多源数据聚合：联查客诉表complaints和系统操作日志表operation_logs，按时间倒序返回完整流水。"
    )
    @GetMapping("/history/{companyId}")
    @PreAuthorize("hasAuthority('sys:company:credit')")
    public Result<List<CreditChangeItemVO>> getCreditChangeHistory(
            @Parameter(description = "企业ID", required = true, example = "123") @PathVariable Long companyId) {
        List<CreditChangeItemVO> result = companyCreditService.getCreditChangeHistory(companyId);
        return Result.success(result);
    }
    
    @Operation(
        summary = "企业信用评级人工高精干预",
        description = "核心风控修改接口，处理管理员的手动加分/减分高危操作，需要adjust_company_credit权限。\n" +
                "事务原子性保护：确保信用分更新和审计日志写入的一致性。\n" +
                "数据安全校验：确保修改后的企业总信用分处于 0 到 100 之间。\n" +
                "审计留痕：强制写入operation_logs表，详细记录操作人、动作、目标企业及调整原因。"
    )
    @PostMapping("/adjust")
    @PreAuthorize("hasAuthority('sys:company:adjust_credit')")
    public Result<Void> adjustCompanyCredit(@Valid @RequestBody CompanyCreditAdjustDTO adjustDTO) {
        // 从SecurityContext中获取当前登录用户ID
        Long operatorId = getCurrentUserId();
        companyCreditService.adjustCompanyCredit(adjustDTO, operatorId);
        return Result.success();
    }
    
    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        SysUser currentUser = (SysUser) authentication.getPrincipal();
        return currentUser.getUserId();
    }
}
