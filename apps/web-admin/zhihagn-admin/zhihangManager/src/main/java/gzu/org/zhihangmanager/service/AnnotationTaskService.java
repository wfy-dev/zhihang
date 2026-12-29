package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.CreateTaskDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ReassignTaskDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AnnotationTaskVO;

/**
 * 标注任务服务接口
 */
public interface AnnotationTaskService {
    
    /**
     * 分页查询标注任务列表
     * 
     * @param pageNum 页码
     * @param pageSize 每页大小
     * @param hrId HR ID（可选）
     * @param status 任务状态（可选）
     * @return 标注任务分页结果
     */
    Page<AnnotationTaskVO> getTaskList(Integer pageNum, Integer pageSize, Long hrId, String status);
    
    /**
     * 获取标注任务详情
     * 
     * @param taskId 任务ID
     * @return 标注任务详情
     */
    AnnotationTaskVO getTaskDetail(Long taskId);
    
    /**
     * 重新指派标注任务
     * 
     * @param dto 重新指派参数
     * @param operatorId 操作人ID
     */
    void reassignTask(ReassignTaskDTO dto, Long operatorId);
    
    /**
     * 创建标注任务
     * 
     * @param dto 创建任务参数
     * @param operatorId 操作人ID
     * @return 新创建的任务ID
     */
    Long createTask(CreateTaskDTO dto, Long operatorId);
}
