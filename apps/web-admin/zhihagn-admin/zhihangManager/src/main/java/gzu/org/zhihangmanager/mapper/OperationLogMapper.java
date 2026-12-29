package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.OperationLog;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface OperationLogMapper extends BaseMapper<OperationLog> {
    
    /**
     * 查询指定用户的操作日志
     */
    List<OperationLog> selectByTargetId(@Param("targetType") String targetType, @Param("targetId") Long targetId);
}
