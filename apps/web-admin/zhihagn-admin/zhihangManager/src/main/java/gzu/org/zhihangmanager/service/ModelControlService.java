package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.GrayRatioAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ModelRollbackDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingScheduleDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingTriggerDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ModelVersionVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingScheduleVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingTaskVO;

/**
 * 模型控制Service
 */
public interface ModelControlService {
    
    /**
     * 分页查询模型版本列表
     */
    Page<ModelVersionVO> getModelVersions(String modelName, Integer pageNum, Integer pageSize);
    
    /**
     * 调整灰度流量比例
     */
    void adjustGrayRatio(GrayRatioAdjustDTO dto);
    
    /**
     * 一键回滚模型
     */
    void rollbackModel(ModelRollbackDTO dto);
    
    /**
     * 手动触发模型训练
     */
    Long triggerManualTraining(TrainingTriggerDTO dto, Long operatorId);
    
    /**
     * 分页查询训练任务历史
     */
    Page<TrainingTaskVO> getTrainingHistory(String modelName, String status, Integer pageNum, Integer pageSize);
    
    /**
     * 获取训练任务详情
     */
    TrainingTaskVO getTrainingTaskDetail(Long taskId);
    
    /**
     * 取消训练任务
     */
    void cancelTrainingTask(Long taskId);
    
    /**
     * 获取训练调度配置列表
     */
    Page<TrainingScheduleVO> getTrainingSchedules(String modelName, Integer pageNum, Integer pageSize);
    
    /**
     * 创建或更新训练调度配置
     */
    void saveOrUpdateTrainingSchedule(TrainingScheduleDTO dto);
    
    /**
     * 启用/禁用训练调度
     */
    void toggleTrainingSchedule(Long scheduleId, Boolean isActive);
    
    /**
     * 删除训练调度配置
     */
    void deleteTrainingSchedule(Long scheduleId);
}
