package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.vo.AnnotationTaskVO;
import gzu.org.zhihangmanager.domain.AnnotationTask;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

/**
 * 标注任务Mapper接口
 */
@Mapper
public interface AnnotationTaskMapper extends BaseMapper<AnnotationTask> {
    
    /**
     * 分页查询标注任务列表
     * 
     * @param page 分页参数
     * @param hrId HR ID（可选）
     * @param status 任务状态（可选）
     * @return 标注任务VO分页结果
     */
    Page<AnnotationTaskVO> selectTaskList(
        Page<AnnotationTask> page,
        @Param("hrId") Long hrId,
        @Param("status") String status
    );
    
    /**
     * 查询标注任务详情
     * 
     * @param taskId 任务ID
     * @return 标注任务详情VO
     */
    AnnotationTaskVO selectTaskDetail(@Param("taskId") Long taskId);
}
