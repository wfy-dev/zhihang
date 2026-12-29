package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.UserBehaviorLog;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface UserBehaviorLogMapper extends BaseMapper<UserBehaviorLog> {
    
    /**
     * 查询指定用户的行为记录列表
     */
    List<UserBehaviorLog> selectByUserId(@Param("userId") Long userId);
    
    /**
     * 统计指定用户在指定天数内的行为次数
     */
    Integer countByUserIdAndDays(@Param("userId") Long userId, @Param("days") Integer days);
    
    /**
     * 批量查询多个用户在指定天数内的行为次数
     */
    java.util.Map<Long, Integer> batchCountByUserIdsAndDays(@Param("userIds") java.util.List<Long> userIds, @Param("days") Integer days);
    
    /**
     * 查询用户行为日志时光轴（含关联实体名称）
     */
    java.util.List<gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO> selectBehaviorTimeline(@Param("userId") Long userId);
}
