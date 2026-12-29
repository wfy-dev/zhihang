package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.BackupTestSchedule;
import org.apache.ibatis.annotations.Mapper;

/**
 * 备份测试调度配置Mapper
 */
@Mapper
public interface BackupTestScheduleMapper extends BaseMapper<BackupTestSchedule> {
}
