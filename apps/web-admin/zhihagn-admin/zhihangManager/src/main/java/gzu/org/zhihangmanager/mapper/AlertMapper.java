package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.Alert;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface AlertMapper extends BaseMapper<Alert> {
    
    /**
     * 查询所有未处理的告警
     */
    List<Alert> selectActiveAlerts();
    
    /**
     * 根据用户ID查询相关告警
     */
    List<Alert> selectByUserId(@Param("userId") Long userId);
    
    /**
     * 根据服务名称查询告警
     */
    List<Alert> selectByServiceName(@Param("serviceName") String serviceName);
}
