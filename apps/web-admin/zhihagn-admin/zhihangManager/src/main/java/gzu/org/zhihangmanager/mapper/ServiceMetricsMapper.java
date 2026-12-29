package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.ServiceMetrics;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.Date;
import java.util.List;

/**
 * 微服务指标Mapper
 */
@Mapper
public interface ServiceMetricsMapper extends BaseMapper<ServiceMetrics> {
    
    /**
     * 查询指定时间范围内的最新指标
     */
    List<ServiceMetrics> selectLatestMetrics(@Param("serviceName") String serviceName, 
                                              @Param("startTime") Date startTime);
    
    /**
     * 查询各服务的健康状态概览
     */
    List<ServiceMetrics> selectHealthOverview();
    
    /**
     * 删除过期指标数据
     */
    int deleteExpiredMetrics(@Param("beforeDate") Date beforeDate);
}
