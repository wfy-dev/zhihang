package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.AssignAnnotationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.InterviewSessionQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.DeviationStatsVO;
import gzu.org.zhihangmanager.controller.admin.vo.InterviewSessionVO;

/**
 * AI智能体质量监控服务接口
 */
public interface AIAgentQualityService {
    
    /**
     * 获取人机评分偏差统计
     * 
     * @param startTime 开始时间（可选）
     * @param endTime 结束时间（可选）
     * @return 偏差统计VO
     */
    DeviationStatsVO getDeviationStatistics(String startTime, String endTime);
    
    /**
     * 分页查询面试会话列表
     * 
     * @param queryDTO 查询参数
     * @return 面试会话分页结果
     */
    Page<InterviewSessionVO> getInterviewSessions(InterviewSessionQueryDTO queryDTO);
    
    /**
     * 获取面试会话详情
     * 
     * @param sessionId 会话ID
     * @return 面试会话详情VO
     */
    InterviewSessionVO getSessionDetail(Long sessionId);
    
    /**
     * 指派标注任务给HR
     * 
     * @param dto 指派参数
     * @param operatorId 操作人ID
     */
    void assignAnnotationTask(AssignAnnotationDTO dto, Long operatorId);
}
