package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.PermissionCodeConstants;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.DataClaimRecord;
import gzu.org.zhihangmanager.service.DataClaimService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

/**
 * 数据认领审核控制器
 */
@Tag(name = "数据认领管理", description = "外部数据认领审核与管理")
@RestController
@RequestMapping("/api/admin/data-claim")
@RequiredArgsConstructor
public class DataClaimController {

    private final DataClaimService dataClaimService;

    @Operation(summary = "获取待审核的认领申请列表")
    @GetMapping("/pending-claims")
    @PreAuthorize("hasAuthority('" + PermissionCodeConstants.ADMIN_DATA_CLAIM_REVIEW + "')")
    public Result<Page<DataClaimRecord>> getPendingClaims(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize) {
        Page<DataClaimRecord> page = dataClaimService.getPendingClaims(pageNum, pageSize);
        return Result.success(page);
    }

    @Operation(summary = "获取已通过的认领申请列表")
    @GetMapping("/approved-claims")
    @PreAuthorize("hasAuthority('" + PermissionCodeConstants.ADMIN_DATA_CLAIM_REVIEW + "')")
    public Result<Page<DataClaimRecord>> getApprovedClaims(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize) {
        Page<DataClaimRecord> page = dataClaimService.getApprovedClaims(pageNum, pageSize);
        return Result.success(page);
    }

    @Operation(summary = "获取已拒绝的认领申请列表")
    @GetMapping("/rejected-claims")
    @PreAuthorize("hasAuthority('" + PermissionCodeConstants.ADMIN_DATA_CLAIM_REVIEW + "')")
    public Result<Page<DataClaimRecord>> getRejectedClaims(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize) {
        Page<DataClaimRecord> page = dataClaimService.getRejectedClaims(pageNum, pageSize);
        return Result.success(page);
    }

    @Operation(summary = "审核认领申请（通过/拒绝）")
    @PostMapping("/review")
    @PreAuthorize("hasAuthority('" + PermissionCodeConstants.ADMIN_DATA_CLAIM_REVIEW + "')")
    public Result<Map<String, Object>> reviewClaim(
            @RequestParam Long claimId,
            @RequestParam String action,
            @RequestParam(required = false) String remark,
            @AuthenticationPrincipal UserDetails userDetails) {
        Map<String, Object> result = dataClaimService.reviewClaim(claimId, action, remark, userDetails);
        if ((Boolean) result.get("success")) {
            return Result.success(result);
        } else {
            return Result.error(500, (String) result.get("message"));
        }
    }
}
