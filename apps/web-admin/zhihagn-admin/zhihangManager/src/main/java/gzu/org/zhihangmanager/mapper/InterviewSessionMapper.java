package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.vo.InterviewSessionVO;
import gzu.org.zhihangmanager.domain.InterviewSession;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.Date;

/**
 * 面试会话Mapper接口
 */
@Mapper
public interface InterviewSessionMapper extends BaseMapper<InterviewSession> {
    
    /**
     * 分页查询带AI评分的面试会话列表（含HR标注信息）
     * 
     * @param page 分页对象
     * @param startTime 开始时间
     * @param endTime 结束时间
     * @param annotationStatus 标注状态（pending/completed）
     * @return 面试会话VO分页结果
     */
    Page<InterviewSessionVO> selectSessionsWithScores(
        Page<?> page,
        @Param("startTime") Date startTime,
        @Param("endTime") Date endTime,
        @Param("annotationStatus") String annotationStatus
    );
    
    /**
     * 获取面试会话详情（含AI评分和HR标注信息）
     * 
     * @param sessionId 会话ID
     * @return 面试会话详情VO
     */
    InterviewSessionVO getSessionDetail(@Param("sessionId") Long sessionId);
}
