package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.BackupRestoreTest;
import org.apache.ibatis.annotations.Mapper;

/**
 * 备份恢复测试记录Mapper
 */
@Mapper
public interface BackupRestoreTestMapper extends BaseMapper<BackupRestoreTest> {
}
