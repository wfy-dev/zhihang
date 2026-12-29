package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.AccountStatusDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.Alert;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.domain.UserBehaviorLog;

import java.util.List;

public interface JobSeekerAdminService {
    /**
     * 分页多条件检索求职者监控列表
     */
    Page<SysUser> getJobSeekerPage(JobSeekerQueryDTO queryDTO);

    /**
     * 获取求职者全量数字化画像详情(含简历和能力雷达快照)
     */
    JobSeekerDetailVO getJobSeekerDetail(Long userId);

    /**
     * 变更账号风控状态(冻结、解封、注销)
     */
    void changeAccountStatus(AccountStatusDTO statusDTO);
    
    /**
     * 查询指定用户的行为记录列表
     */
    List<UserBehaviorLog> getUserBehaviorLogs(Long userId);
    
    /**
     * 获取用户活跃度等级（基于最近7天的行为次数）
     * @return low:低活跃度, medium:中等活跃度, high:高活跃度
     */
    String getUserActivityLevel(Long userId);
    
    /**
     * 记录操作日志
     */
    void logOperation(Long operatorId, String operatorType, String action, String targetType, Long targetId, Object details, String ipAddress);
    
    /**
     * 创建异常预警
     */
    void createAlert(String level, String source, String message);
    
    /**
     * 查询所有未处理的预警
     */
    List<Alert> getActiveAlerts();
    
    /**
     * 查询指定用户的操作日志
     */
    List<OperationLog> getUserOperationLogs(Long userId);
    
    /**
     * 检测用户异常行为并生成预警
     */
    void detectAbnormalBehavior(Long userId);
    
    /**
     * 自动解封所有冻结到期的账号
     * @return 解封的账号数量
     */
    int autoUnfreezeExpiredAccounts();
    
    /**
     * 【接口三】查询用户行为日志时光轴（含关联实体名称）
     * @param userId 用户ID
     * @return 按时间倒序的行为日志列表（最多100条）
     */
    List<BehaviorTimelineVO> getBehaviorTimeline(Long userId);
}
