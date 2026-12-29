package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.JobBanDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobRegulateQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobRejectDTO; // 新增引入
import gzu.org.zhihangmanager.controller.admin.vo.JobBanHistoryVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobRegulateVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.JobRegulateService;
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
 * 岗位监管管理控制器
 */
@Tag(name = "岗位监管管理", description = "岗位监管、违规下架、处罚历史等接口")
@RestController
@RequestMapping("/api/admin/job-regulate")
@RequiredArgsConstructor
public class JobRegulateController {
    
    private final JobRegulateService jobRegulateService;
    
    @Operation(
        summary = "岗位监管大盘多条件分页检索",
        description = "支撑前端监管主表格的数据加载、分页与复杂多条件筛选，默认按被举报次数降序排列。\n" +
                "支持岗位名、企业名、状态页签、薪资范围等多条件筛选，LEFT JOIN companies表获取企业信息。"
    )
    @PostMapping("/list")
    @PreAuthorize("hasAuthority('sys:job:audit')")
    public Result<Page<JobRegulateVO>> getJobRegulatePage(@Valid @RequestBody JobRegulateQueryDTO queryDTO) {
        Page<JobRegulateVO> result = jobRegulateService.getJobRegulatePage(queryDTO);
        return Result.success(result);
    }

    @Operation(
            summary = "审核通过岗位发布申请",
            description = "将待审核(pending)的岗位状态变更为已上线(active)，使其在C端可见。"
    )
    @PostMapping("/audit/{jobId}/approve")
    @PreAuthorize("hasAuthority('sys:job:audit')")
    public Result<Void> approveJob(
            @Parameter(description = "岗位ID", required = true, example = "123") @PathVariable Long jobId) {
        Long operatorId = getCurrentUserId();
        jobRegulateService.approveJob(jobId, operatorId);
        return Result.success();
    }

    @Operation(
            summary = "审核驳回岗位发布申请",
            description = "将待审核(pending)的岗位状态变更为已驳回(rejected)，并记录驳回原因。"
    )
    @PostMapping("/audit/{jobId}/reject")
    @PreAuthorize("hasAuthority('sys:job:audit')")
    public Result<Void> rejectJob(
            @Parameter(description = "岗位ID", required = true, example = "123") @PathVariable Long jobId,
            @Valid @RequestBody JobRejectDTO rejectDTO) {
        Long operatorId = getCurrentUserId();
        jobRegulateService.rejectJob(jobId, rejectDTO.getReason(), operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "岗位违规下架与一键信令联动通知",
        description = "核心风控高危接口，处理强制下架动作，联动通知HR并扣除企业信用分，需要ban_job权限。\n" +
                "【断路拦截一】变更岗位状态为banned，瞬间让该岗位从C端消失。\n" +
                "【断路拦截二】一键信令级联动通知：向该企业名下所有HR发送站内信。\n" +
                "【断路拦截三】惩罚性企业信用扣分：直接重扣该企业信用分15分。\n" +
                "【审计留痕】写入operation_logs表，记录完整的下架证据链条。"
    )
    @PostMapping("/ban")
    @PreAuthorize("hasAuthority('sys:job:ban')")
    public Result<Void> banJob(@Valid @RequestBody JobBanDTO banDTO) {
        // 从SecurityContext中获取当前登录用户ID
        Long operatorId = getCurrentUserId();
        jobRegulateService.banJob(banDTO, operatorId);
        return Result.success();
    }
    
    @Operation(
        summary = "下架处罚历史流水查看",
        description = "为前端弹窗提供历史谁在什么时间、因为什么具体原因下架该岗位的明细数据。\n" +
                "联查operation_logs表中action='ban_job'的记录，反序列化JSONB格式的details字段。"
    )
    @GetMapping("/ban-history/{jobId}")
    @PreAuthorize("hasAuthority('sys:job:audit')")
    public Result<List<JobBanHistoryVO>> getJobBanHistory(
            @Parameter(description = "岗位ID", required = true, example = "456") @PathVariable Long jobId) {
        List<JobBanHistoryVO> result = jobRegulateService.getJobBanHistory(jobId);
        return Result.success(result);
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
