package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.AlertNotification;
import org.apache.ibatis.annotations.Mapper;

/**
 * 告警通知记录Mapper
 */
@Mapper
public interface AlertNotificationMapper extends BaseMapper<AlertNotification> {
}
