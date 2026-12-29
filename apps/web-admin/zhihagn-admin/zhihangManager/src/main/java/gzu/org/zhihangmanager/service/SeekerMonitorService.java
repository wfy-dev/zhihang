package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.SysUser;

import java.util.Date;
import java.util.List;

public interface SeekerMonitorService {
    /**
     * 接口一：求职者大盘多条件分页检索接口
     */
    Page<SysUser> getJobSeekerPage(JobSeekerQueryDTO queryDTO);

    /**
     * 接口二：求职者数字化画像全量详情接口
     */
    JobSeekerDetailVO getJobSeekerDetail(Long userId);

    /**
     * 接口三：求职者高频动态行为时光轴接口
     */
    List<BehaviorTimelineVO> getBehaviorTimeline(Long userId);

    /**
     * 接口四：求职者风控状态人工断路器接口（一键联动）
     */
    void changeAccountStatus(Long userId, String action, String reason, Date frozenExpire, Long operatorId);

    /**
     * 接口五：求职者异常行为检测接口
     */
    void detectAbnormalBehavior(Long userId);
}