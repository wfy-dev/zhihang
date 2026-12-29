package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.AlertAggregation;
import org.apache.ibatis.annotations.Mapper;

/**
 * 告警聚合Mapper
 */
@Mapper
public interface AlertAggregationMapper extends BaseMapper<AlertAggregation> {
}
