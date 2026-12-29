package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.Annotation;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * HR标注Mapper接口
 */
@Mapper
public interface AnnotationMapper extends BaseMapper<Annotation> {
    
    /**
     * 根据会话ID查询HR标注记录
     * 
     * @param sessionId 会话ID
     * @return 标注列表
     */
    List<Annotation> selectBySessionId(@Param("sessionId") Long sessionId);
    
    /**
     * 统计某HR的标注数量
     * 
     * @param hrId HR ID
     * @return 标注数量
     */
    int countByHrId(@Param("hrId") Long hrId);
}
