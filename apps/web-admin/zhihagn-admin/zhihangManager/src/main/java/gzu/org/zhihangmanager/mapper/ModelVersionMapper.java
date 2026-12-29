package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.ModelVersion;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

/**
 * 模型版本Mapper
 */
@Mapper
public interface ModelVersionMapper extends BaseMapper<ModelVersion> {
    
    /**
     * 更新模型灰度比例和状态
     */
    int updateGrayRatio(@Param("modelId") Integer modelId, 
                        @Param("grayRatio") Integer grayRatio, 
                        @Param("status") String status);
    
    /**
     * 回滚模型状态
     */
    int rollbackModel(@Param("modelId") Integer modelId);
    
    /**
     * 激活指定模型为生产版本
     */
    int activateAsProduction(@Param("modelId") Integer modelId);
}
