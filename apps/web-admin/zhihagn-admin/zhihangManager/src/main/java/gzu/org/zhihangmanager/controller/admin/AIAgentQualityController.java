package gzu.org.zhihangmanager.controller.admin;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.controller.admin.dto.AssignAnnotationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.InterviewSessionQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.DeviationStatsVO;
import gzu.org.zhihangmanager.controller.admin.vo.InterviewSessionVO;
import gzu.org.zhihangmanager.domain.HrProfile;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.HrProfileMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.AIAgentQualityService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * AI智能体质量监控控制器
 * 
 * ============================================================
 *  提供两大核心能力：
 *  1. 人机评分对齐与监控 —— 跟踪AI面试官与HR抽检打分的偏差率
 *  2. 指派标注任务 —— 给企业HR派发优秀回答的打标任务
 * ============================================================
 */
@RestController
@RequestMapping("/api/admin/ai/quality")
@RequiredArgsConstructor
@Tag(name = "AI智能体调控中心", description = "人机评分对齐与监控、指派标注任务等功能")
public class AIAgentQualityController {
    
    private final AIAgentQualityService qualityService;
    private final SysUserMapper userMapper;
    private final HrProfileMapper hrProfileMapper;
    
    /**
     * 接口一：获取人机评分偏差统计
     * 
     * @param startTime 开始时间（可选）
     * @param endTime 结束时间（可选）
     * @return 偏差统计VO，包含今日场次、平均偏差率、待标注数等
     */
    @GetMapping("/deviation-stats")
    @PreAuthorize("hasAuthority('sys:ai:quality')")
    @Operation(
        summary = "【接口一】获取人机评分偏差统计",
        description = "返回今日AI面试场次、人机评分平均偏差率、最大/最小偏差、待标注任务数、已完成标注数等核心指标。\n\n" +
                      "支持按时间范围筛选统计数据。前端每30秒轮询一次以更新实时数据。"
    )
    public Result<DeviationStatsVO> getDeviationStats(
            @Parameter(description = "开始时间", example = "2026-05-01 00:00:00") 
            @RequestParam(required = false) String startTime,
            @Parameter(description = "结束时间", example = "2026-05-31 23:59:59") 
            @RequestParam(required = false) String endTime) {
        DeviationStatsVO stats = qualityService.getDeviationStatistics(startTime, endTime);
        return Result.success(stats);
    }
    
    /**
     * 接口二：分页查询面试会话列表
     * 
     * @param queryDTO 查询参数（包含时间范围、偏差阈值、标注状态等筛选条件）
     * @return 分页的面试会话列表，每条数据包含AI评分、HR标注分、偏差值等
     */
    @PostMapping("/sessions/list")
    @PreAuthorize("hasAuthority('sys:ai:quality')")
    @Operation(
        summary = "【接口二】分页查询面试会话列表",
        description = "为前端提供多条件筛选的面试会话列表。支持按时间范围、偏差率阈值、标注状态筛选。\n\n" +
                      "返回数据包含：求职者姓名、应聘岗位、AI评分、HR标注分、偏差值、标注状态、面试时间等。\n" +
                      "排序按面试时间倒序，优先展示最新完成的面试。"
    )
    public Result<Page<InterviewSessionVO>> getSessionsList(@Valid @RequestBody InterviewSessionQueryDTO queryDTO) {
        Page<InterviewSessionVO> result = qualityService.getInterviewSessions(queryDTO);
        return Result.success(result);
    }
    
    /**
     * 接口二补充：获取面试会话详情
     * 
     * @param sessionId 会话ID
     * @return 面试会话详情，包含完整的AI评分和HR标注信息
     */
    @GetMapping("/sessions/{sessionId}")
    @PreAuthorize("hasAuthority('sys:ai:quality')")
    @Operation(
        summary = "获取面试会话详情",
        description = "根据会话ID获取单条面试会话的详细信息，包含AI评分、HR标注分、偏差值、问答记录等。\n\n" +
                      "用于管理员查看特定面试的完整信息。需要 'sys:ai:quality' 权限。"
    )
    public Result<InterviewSessionVO> getSessionDetail(
            @Parameter(description = "会话ID", required = true) @PathVariable Long sessionId) {
        InterviewSessionVO detail = qualityService.getSessionDetail(sessionId);
        return Result.success(detail);
    }
    
    /**
     * 接口三：指派标注任务
     * 
     * @param dto 指派参数（包含会话ID、HR ID、标注说明）
     * @return 操作结果
     */
    @PostMapping("/assign-annotation")
    @PreAuthorize("hasAuthority('sys:ai:quality')")
    @Operation(
        summary = "【接口三】指派标注任务",
        description = "给企业HR派发优秀回答的打标任务。管理员选择需要标注的面试会话和负责标注的HR，填写标注说明后提交。\n\n" +
                      "系统会：\n" +
                      "1. 校验面试会话和HR的有效性\n" +
                      "2. 记录操作日志到operation_logs表\n" +
                      "3. （TODO）向HR发送站内通知\n\n" +
                      "需要 'sys:ai:quality' 权限。"
    )
    public Result<Void> assignAnnotation(@Valid @RequestBody AssignAnnotationDTO dto) {
        Long operatorId = getCurrentUserId();
        qualityService.assignAnnotationTask(dto, operatorId);
        return Result.success();
    }
    
    /**
     * 接口四：获取HR用户列表
     * 
     * @return HR用户列表，包含userId和username
     */
    @GetMapping("/hr-list")
    @PreAuthorize("hasAuthority('sys:ai:quality')")
    @Operation(
        summary = "【接口四】获取HR用户列表",
        description = "获取系统中所有HR用户的列表，用于指派标注任务时选择负责的HR。\n\n" +
                      "返回数据包含：用户ID、用户名、真实姓名（如果有）。\n" +
                      "需要 'sys:ai:quality' 权限。"
    )
    public Result<List<Map<String, Object>>> getHRList() {
        try {
            // 查询所有HR角色的用户
            LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<>();
            wrapper.eq(SysUser::getRoleType, "HR")
                   .eq(SysUser::getStatus, "ACTIVE")
                   .orderByAsc(SysUser::getUsername);
            
            List<SysUser> hrUsers = userMapper.selectList(wrapper);
            
            // 转换为前端需要的格式
            List<Map<String, Object>> hrList = hrUsers.stream().map(user -> {
                Map<String, Object> hrInfo = new HashMap<>();
                hrInfo.put("userId", user.getUserId());
                hrInfo.put("username", user.getUsername());
                return hrInfo;
            }).collect(Collectors.toList());
            
            return Result.success(hrList);
        } catch (Exception e) {
            return Result.error(500, "获取HR列表失败：" + e.getMessage());
        }
    }
    
    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.getPrincipal() instanceof SysUser) {
            return ((SysUser) authentication.getPrincipal()).getUserId();
        }
        throw new RuntimeException("未获取到当前用户信息");
    }
}
