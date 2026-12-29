package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.AccountStatusDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.Alert;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.domain.UserBehaviorLog;
import gzu.org.zhihangmanager.service.JobSeekerAdminService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "求职者管理模块", description = "后台管理员对求职者的监控、画像查看及风控操作")
@RestController
@RequestMapping("/api/admin/seeker")
public class JobSeekerAdminController {

    @Autowired
    private JobSeekerAdminService seekerAdminService;

    @Operation(
        summary = "【功能1】分页多条件检索求职者列表 - 数据大盘主页",
        description = "支持7种筛选条件复合查询：\n" +
                "1. 用户名/真实姓名模糊搜索\n" +
                "2. 毕业高校名称筛选\n" +
                "3. 最高学历高精筛选（Bachelor/Master/PhD）\n" +
                "4. 账户状态分类检索（active/frozen/banned）\n" +
                "5. 注册时间区间筛选\n" +
                "6. 活跃度等级筛选（low/medium/high）\n" +
                "7. 自定义行为次数阈值降维筛选\n" +
                "点击'查询'自动重置页码为1；点击'重置'清空所有条件。需要 'sys:seeker:list' 权限。"
    )
    @PostMapping("/list")
    @PreAuthorize("hasAuthority('sys:seeker:list')")
    public Result<Page<SysUser>> getSeekerPage(@RequestBody JobSeekerQueryDTO queryDTO) {
        Page<SysUser> data = seekerAdminService.getJobSeekerPage(queryDTO);
        return Result.success(data);
    }

    @Operation(
        summary = "【接口二】获取求职者全量数字化画像详情",
        description = "点击【查看画像】时，为前端抽屉提供所有维度的透视数据。\n" +
                "1. 通过 userId 单条查询求职者主画像信息\n" +
                "2. 查询 ability_radar 表，获取最新的五维能力雷达小分\n" +
                "3. 查询 resume_parsed 表，通过 LIMIT 1 抓取大模型最新解析出的结构化技术树（JSONB 格式）\n" +
                "4. 将上述数据拼装为一个完整的 JobSeekerDetailVO 返回给前端。需要 'sys:seeker:list' 权限。"
    )
    @GetMapping("/detail/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:list')")
    public Result<JobSeekerDetailVO> getSeekerDetail(@PathVariable Long userId) {
        JobSeekerDetailVO detail = seekerAdminService.getJobSeekerDetail(userId);
        return Result.success(detail);
    }

    @Operation(
        summary = "【功能2】变更账号风控状态 - 冻结/解封/注销",
        description = "高危操作：对求职者账号进行冻结、解封或注销。\n" +
                "【功能2.1】权限控制：需要 'sys:seeker:status' 高危治理权限。\n" +
                "【功能2.2】动态限时冻结：传入 status='frozen' 和 freezeDays（如7天），系统自动计算到期时间。\n" +
                "【功能2.3】解封操作：传入 status='active'，清除 frozen_expire，状态回滚为 active。\n" +
                "【功能2.4】永久封禁：传入 status='banned'，账号永久不可用（不可逆）。\n" +
                "后端自动记录操作日志并检测异常行为。"
    )
    @PostMapping("/status")
    @PreAuthorize("hasAuthority('sys:seeker:status')")
    public Result<Void> changeAccountStatus(@RequestBody AccountStatusDTO statusDTO) {
        seekerAdminService.changeAccountStatus(statusDTO);
        return Result.success();
    }
    
    @Operation(
        summary = "查询用户行为记录",
        description = "获取指定求职者的所有行为记录，包括浏览、搜索、收藏等操作。需要 'sys:seeker:behavior' 权限。"
    )
    @GetMapping("/behavior/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:behavior')")
    public Result<List<UserBehaviorLog>> getUserBehaviorLogs(@PathVariable Long userId) {
        List<UserBehaviorLog> logs = seekerAdminService.getUserBehaviorLogs(userId);
        return Result.success(logs);
    }
    
    @Operation(
        summary = "【接口三】查询用户行为日志时光轴（含关联实体名称）",
        description = "为前端抽屉中的时光轴提供数据流。\n" +
                "多表联查 user_behavior_logs 及关联的 jobs/companies/interview_experiences/learning_resources 表。\n" +
                "根据 target_type 动态匹配出具体的实体名称（岗位名、公司名或文章标题）。\n" +
                "按时间倒序返回最多100条记录，保障高频交互的加载性能。需要 'sys:seeker:behavior' 权限。"
    )
    @GetMapping("/timeline/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:behavior')")
    public Result<List<BehaviorTimelineVO>> getBehaviorTimeline(@PathVariable Long userId) {
        List<BehaviorTimelineVO> timeline = seekerAdminService.getBehaviorTimeline(userId);
        return Result.success(timeline);
    }
    
    @Operation(
        summary = "获取用户活跃度等级",
        description = "基于最近7天的行为次数计算活跃度等级（low/medium/high）。需要 'sys:seeker:behavior' 权限。"
    )
    @GetMapping("/activity/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:behavior')")
    public Result<String> getUserActivityLevel(@PathVariable Long userId) {
        String activityLevel = seekerAdminService.getUserActivityLevel(userId);
        return Result.success(activityLevel);
    }
    
    @Operation(
        summary = "查询所有未处理的异常预警",
        description = "获取系统中所有未处理的异常操作预警列表。需要 'sys:seeker:list' 权限。"
    )
    @GetMapping("/alerts")
    @PreAuthorize("hasAuthority('sys:seeker:list')")
    public Result<List<Alert>> getActiveAlerts() {
        List<Alert> alerts = seekerAdminService.getActiveAlerts();
        return Result.success(alerts);
    }
    
    @Operation(
        summary = "查询用户操作日志",
        description = "获取指定求职者的所有操作日志，包括冻结、解封、注销等历史记录。需要 'sys:seeker:behavior' 权限。"
    )
    @GetMapping("/logs/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:behavior')")
    public Result<List<OperationLog>> getUserOperationLogs(@PathVariable Long userId) {
        List<OperationLog> logs = seekerAdminService.getUserOperationLogs(userId);
        return Result.success(logs);
    }
    
    @Operation(
        summary = "检测用户异常行为",
        description = "手动触发对指定用户的异常行为检测，生成相应的预警。需要 'sys:seeker:status' 权限。"
    )
    @PostMapping("/detect/{userId}")
    @PreAuthorize("hasAuthority('sys:seeker:status')")
    public Result<Void> detectAbnormalBehavior(@PathVariable Long userId) {
        seekerAdminService.detectAbnormalBehavior(userId);
        return Result.success();
    }
    
    @Operation(
        summary = "【功能2.3】手动触发自动解封任务",
        description = "立即执行一次冻结到期账号的自动解封检查，无需等待定时任务。需要 'sys:seeker:status' 权限。"
    )
    @PostMapping("/auto-unfreeze")
    @PreAuthorize("hasAuthority('sys:seeker:status')")
    public Result<Integer> triggerAutoUnfreeze() {
        int count = seekerAdminService.autoUnfreezeExpiredAccounts();
        return Result.success(count);
    }
}
