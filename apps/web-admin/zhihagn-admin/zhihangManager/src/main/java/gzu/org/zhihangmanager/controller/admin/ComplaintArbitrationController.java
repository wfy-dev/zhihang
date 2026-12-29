package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintArbitrationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintDetailVO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintVO;
import gzu.org.zhihangmanager.service.ComplaintArbitrationService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

/**
 * 客诉仲裁管理控制器
 */
@RestController
@RequestMapping("/api/admin/complaint")
@RequiredArgsConstructor
@Tag(name = "客诉仲裁管理", description = "提供客诉工单查询、详情查看与仲裁下发功能")
public class ComplaintArbitrationController {
    
    private final ComplaintArbitrationService complaintArbitrationService;
    
    /**
     * 接口一：客诉工单分页大盘接口
     * 
     * @param queryDTO 查询参数（包含状态、目标类型、时间范围等筛选条件）
     * @return 分页的客诉工单列表，每条数据包含举报人姓名和目标名称
     */
    @PostMapping("/list")
    @PreAuthorize("hasAuthority('sys:complaint:arbitration')")
    @Operation(
        summary = "客诉工单分页大盘接口",
        description = "为前端提供多条件筛选的客诉列表。根据状态、时间、对象类型分页查询complaints表，LEFT JOIN users表获取举报人名称，以及目标企业/岗位的名称。排序按created_at倒序，优先处理最新工单。"
    )
    public Result<Page<ComplaintVO>> getComplaintPage(@Valid @RequestBody ComplaintQueryDTO queryDTO) {
        Page<ComplaintVO> result = complaintArbitrationService.getComplaintPage(queryDTO);
        return Result.success(result);
    }
    
    /**
     * 接口二：客诉证据链与对象详情获取接口
     * 
     * @param complaintId 客诉ID
     * @return 客诉详情与涉事对象实时信息（包含证据JSONB、企业信用分、岗位状态等）
     */
    @GetMapping("/detail/{complaintId}")
    @PreAuthorize("hasAuthority('sys:complaint:arbitration')")
    @Operation(
        summary = "客诉证据链与对象详情获取接口",
        description = "前端点击【审阅】拉出抽屉时调用，获取全量证据与涉事企业/岗位现状。不仅返回客诉表里的evidence(JSONB)，还跨表查询涉事job的实时状态和company的实时信用分。打包返回，避免前端发3次请求。"
    )
    public Result<ComplaintDetailVO> getComplaintDetail(
            @Parameter(description = "客诉ID", example = "789") @PathVariable Long complaintId) {
        ComplaintDetailVO detail = complaintArbitrationService.getComplaintDetail(complaintId);
        return Result.success(detail);
    }
    
    /**
     * 接口三：一键下发仲裁与多维惩戒接口（核心高危）
     * 
     * @param arbitrationDTO 仲裁参数（包含仲裁书、是否下架岗位、扣除信用分数等）
     * @return 操作结果
     */
    @PostMapping("/arbitrate")
    @PreAuthorize("hasAuthority('sys:complaint:verdict')")
    @Operation(
        summary = "一键下发仲裁与多维惩戒接口（核心高危）",
        description = "处理前端提交的仲裁书与惩戒措施。步骤1：更新complaints表状态为resolved，写入verdict和processed_by。步骤2：风控断路器-如果勾选下架则UPDATE jobs SET status='rejected'。步骤3：风控惩戒-扣除企业信用分。步骤4：审计留痕-写入operation_logs(JSONB格式)。步骤5：双向信令通知-向user_notifications插入两条站内信（求职者和HR）。"
    )
    public Result<Void> arbitrateComplaint(@Valid @RequestBody ComplaintArbitrationDTO arbitrationDTO) {
        Long operatorId = getCurrentUserId();
        complaintArbitrationService.arbitrateComplaint(arbitrationDTO, operatorId);
        return Result.success();
    }
    
    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof gzu.org.zhihangmanager.domain.SysUser) {
            return ((gzu.org.zhihangmanager.domain.SysUser) authentication.getPrincipal()).getUserId();
        }
        throw new RuntimeException("未获取到当前用户信息");
    }
}
