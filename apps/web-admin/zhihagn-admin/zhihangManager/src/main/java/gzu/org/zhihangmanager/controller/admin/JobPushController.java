package gzu.org.zhihangmanager.controller.admin;

import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.domain.JobPushRecord;
import gzu.org.zhihangmanager.service.JobPushService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 岗位批量推送控制器
 */
@Tag(name = "岗位批量推送", description = "管理员向外部数据人员批量推送岗位")
@RestController
@RequestMapping("/api/admin/job-push")
@RequiredArgsConstructor
public class JobPushController {

    private final JobPushService jobPushService;

    /**
     * 批量推送请求DTO
     */
    @Data
    public static class BatchPushRequest {
        // 方式1：直接推送给用户
        private List<Long> userIds;
        
        // 方式2：推送到外部数据记录
        private String dataSource; // record1 或 record2
        private List<Long> externalRecordIds;
        
        // 岗位列表
        private List<Long> jobIds;
        
        // 推送方式
        private String pushType = "manual";
        
        // 备注
        private String remark;
    }

    @Operation(summary = "批量推送岗位")
    @PostMapping("/batch")
    public Result<Integer> batchPushJobs(@RequestBody BatchPushRequest request, Authentication authentication) {
        Long pushedBy = getCurrentUserId(authentication);
        
        int count;
        if (request.getUserIds() != null && !request.getUserIds().isEmpty()) {
            // 方式1：直接推送给用户
            count = jobPushService.batchPushJobsToUsers(
                request.getUserIds(),
                request.getJobIds(),
                request.getPushType(),
                pushedBy,
                request.getRemark()
            );
        } else if (request.getExternalRecordIds() != null && !request.getExternalRecordIds().isEmpty()) {
            // 方式2：推送到外部数据记录
            count = jobPushService.batchPushJobsToExternalRecords(
                request.getDataSource(),
                request.getExternalRecordIds(),
                request.getJobIds(),
                request.getPushType(),
                pushedBy,
                request.getRemark()
            );
        } else {
            return Result.error(400, "请指定接收人（userIds 或 externalRecordIds）");
        }
        
        return Result.success(count);
    }

    @Operation(summary = "获取用户的岗位推送记录")
    @GetMapping("/records")
    public Result<List<JobPushRecord>> getUserPushRecords(
            @RequestParam(required = false) String status,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            Authentication authentication) {
        Long userId = getCurrentUserId(authentication);
        List<JobPushRecord> records = jobPushService.getUserPushRecords(userId, status, page, pageSize);
        return Result.success(records);
    }

    @Operation(summary = "更新推送记录状态")
    @PutMapping("/records/{id}/status")
    public Result<Void> updateRecordStatus(@PathVariable Long id, @RequestParam String status) {
        jobPushService.updateRecordStatus(id, status);
        return Result.success(null);
    }

    @Operation(summary = "标记为已查看")
    @PostMapping("/records/{id}/view")
    public Result<Void> markAsViewed(@PathVariable Long id) {
        jobPushService.markAsViewed(id);
        return Result.success(null);
    }

    @Operation(summary = "统计未读推送数量")
    @GetMapping("/unread-count")
    public Result<Long> getUnreadCount(Authentication authentication) {
        Long userId = getCurrentUserId(authentication);
        long count = jobPushService.countUserPushRecords(userId, "pending");
        return Result.success(count);
    }

    /**
     * 从认证信息中获取当前用户ID
     */
    private Long getCurrentUserId(Authentication authentication) {
        // TODO: 根据实际的安全配置实现
        return 1L;
    }
}
