package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.DataBackup;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.Date;
import java.util.List;
import java.util.Map;

/**
 * 数据备份Mapper
 */
@Mapper
public interface DataBackupMapper extends BaseMapper<DataBackup> {
    
    /**
     * 查询备份统计信息
     */
    Map<String, Object> selectBackupStatistics();
    
    /**
     * 查询过期的备份记录
     */
    List<DataBackup> selectExpiredBackups(@Param("currentDate") Date currentDate);
    
    /**
     * 删除过期备份记录
     */
    int deleteExpiredBackups(@Param("beforeDate") Date beforeDate);
}
