package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.SeekerMonitorService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.Parameters;
import io.swagger.v3.oas.annotations.enums.ParameterIn;
import io.swagger.v3.oas.annotations.media.Schema;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.Date;
import java.util.List;

@Tag(name = "求职者监控服务", description = "提供高性能的求职者全景监控 API 接口")
@RestController
@RequestMapping("/api/admin/seeker-monitor")
public class SeekerMonitorController {

    @Autowired
    private SeekerMonitorService seekerMonitorService;

    @Operation(summary = "接口一：求职者大盘多条件分页检索接口",
            description = "支持主大盘表格的数据异步加载与筛选。底层通过 LEFT JOIN 关联 users 和 job_seeker_profiles，并动态计算活跃度。")
    @PostMapping("/list")
    @PreAuthorize("hasAuthority('sys:seeker:list')")
    public Result<Page<SysUser>> getSeekerPage(@RequestBody JobSeekerQueryDTO queryDTO) {
        return Result.success(seekerMonitorService.getJobSeekerPage(queryDTO));
    }

    @Operation(summary = "接口二：求职者数字化画像全量详情接口",
            description = "一键为前端提供雷达图数据与大模型结构化简历数据。")
    @Parameters({
            @Parameter(name = "userId", description = "求职者用户ID", required = true, in = ParameterIn.PATH)
    })
    @GetMapping("/detail/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:list')")
    public Result<JobSeekerDetailVO> getSeekerDetail(@PathVariable Long userId) {
        return Result.success(seekerMonitorService.getJobSeekerDetail(userId));
    }

    @Operation(summary = "接口三：求职者高频动态行为时光轴接口",
            description = "为抽屉内的 el-timeline 时光轴组件提供按时间倒序的行为流水，并对行为类型进行可读性转换。")
    @Parameters({
            @Parameter(name = "userId", description = "求职者用户ID", required = true, in = ParameterIn.PATH)
    })
    @GetMapping("/timeline/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:behavior')")
    public Result<List<BehaviorTimelineVO>> getBehaviorTimeline(@PathVariable Long userId) {
        return Result.success(seekerMonitorService.getBehaviorTimeline(userId));
    }

    @Operation(summary = "接口四：求职者风控状态人工断路器接口（一键联动）",
            description = "处理前端【冻结/解封/注销】按钮点击后的高危风控状态流转，并联动挂起相关业务流程。")
    @PostMapping("/status")
    @PreAuthorize("hasAuthority('sys:seeker:status')")
    public Result<Void> changeAccountStatus(@RequestBody SeekerStatusRequest request) {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        SysUser currentUser = (SysUser) authentication.getPrincipal();
        seekerMonitorService.changeAccountStatus(request.getUserId(), request.getAction(), request.getReason(), request.getFrozenExpire(), currentUser.getUserId());
        return Result.success();
    }

    @Operation(summary = "接口五：求职者异常行为检测接口",
            description = "对指定求职者进行异常行为检测，分析其行为模式并生成预警报告。")
    @Parameters({
            @Parameter(name = "userId", description = "求职者用户ID", required = true, in = ParameterIn.PATH)
    })
    @PostMapping("/detect/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:detect')")
    public Result<Void> detectAbnormalBehavior(@PathVariable Long userId) {
        seekerMonitorService.detectAbnormalBehavior(userId);
        return Result.success();
    }

    @Data
    @Schema(description = "求职者状态变更请求体")
    public static class SeekerStatusRequest {
        @Schema(description = "目标用户ID", required = true)
        private Long userId;

        @Schema(description = "操作类型", required = true, allowableValues = {"freeze", "unfreeze", "delete"})
        private String action;

        @Schema(description = "处罚原因（冻结或注销时必填）")
        private String reason;

        @Schema(description = "冻结到期时间（执行冻结操作时可选）")
        private Date frozenExpire;
    }
}