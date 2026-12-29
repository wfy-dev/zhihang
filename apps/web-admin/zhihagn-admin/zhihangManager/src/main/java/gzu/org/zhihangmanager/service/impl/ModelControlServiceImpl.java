package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import gzu.org.zhihangmanager.controller.admin.dto.GrayRatioAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ModelRollbackDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingScheduleDTO;
import gzu.org.zhihangmanager.controller.admin.dto.TrainingTriggerDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ModelVersionVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingScheduleVO;
import gzu.org.zhihangmanager.controller.admin.vo.TrainingTaskVO;
import gzu.org.zhihangmanager.domain.ModelTrainingSchedule;
import gzu.org.zhihangmanager.domain.ModelTrainingTask;
import gzu.org.zhihangmanager.domain.ModelVersion;
import gzu.org.zhihangmanager.mapper.ModelTrainingScheduleMapper;
import gzu.org.zhihangmanager.mapper.ModelTrainingTaskMapper;
import gzu.org.zhihangmanager.mapper.ModelVersionMapper;
import gzu.org.zhihangmanager.service.ModelControlService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * 模型控制Service实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class ModelControlServiceImpl implements ModelControlService {
    
    private final ModelVersionMapper modelVersionMapper;
    private final ModelTrainingTaskMapper modelTrainingTaskMapper;
    private final ModelTrainingScheduleMapper modelTrainingScheduleMapper;
    private final ObjectMapper objectMapper = new ObjectMapper();
    
    @Override
    public Page<ModelVersionVO> getModelVersions(String modelName, Integer pageNum, Integer pageSize) {
        log.info("查询模型版本列表，modelName: {}, pageNum: {}, pageSize: {}", modelName, pageNum, pageSize);
        
        Page<ModelVersion> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<ModelVersion> wrapper = new LambdaQueryWrapper<>();
        
        // 只有当modelName不为null且不为空字符串时才添加过滤条件
        if (modelName != null && !modelName.trim().isEmpty()) {
            wrapper.eq(ModelVersion::getModelName, modelName);
        }
        
        wrapper.orderByDesc(ModelVersion::getCreatedAt);
        
        Page<ModelVersion> modelPage = modelVersionMapper.selectPage(page, wrapper);
        
        // 转换为VO，并反序列化metrics JSONB字段
        Page<ModelVersionVO> voPage = new Page<>();
        voPage.setCurrent(modelPage.getCurrent());
        voPage.setSize(modelPage.getSize());
        voPage.setTotal(modelPage.getTotal());
        
        List<ModelVersionVO> voList = modelPage.getRecords().stream()
            .map(this::convertToVO)
            .collect(Collectors.toList());
        
        voPage.setRecords(voList);
        
        log.info("查询完成，共 {} 条记录", voPage.getTotal());
        return voPage;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void adjustGrayRatio(GrayRatioAdjustDTO dto) {
        log.info("调整灰度流量比例，modelId: {}, grayRatio: {}", dto.getModelId(), dto.getGrayRatio());
        
        // 1. 查询当前模型信息
        ModelVersion model = modelVersionMapper.selectById(dto.getModelId());
        if (model == null) {
            throw new IllegalArgumentException("模型不存在，ID: " + dto.getModelId());
        }
        
        // 2. 确定状态：如果灰度比例>0则设为gray，否则设为test
        String newStatus = dto.getGrayRatio() > 0 ? "gray" : "test";
        
        // 3. 更新数据库
        int rows = modelVersionMapper.updateGrayRatio(dto.getModelId(), dto.getGrayRatio(), newStatus);
        if (rows == 0) {
            throw new RuntimeException("更新灰度比例失败");
        }
        
        // 4. TODO: 发布Redis Pub/Sub消息通知网关更新路由权重
        // redisTemplate.convertAndSend("model:gray:ratio:update", 
        //     String.format("{\"modelId\":%d,\"grayRatio\":%d}", dto.getModelId(), dto.getGrayRatio()));
        
        log.info("灰度流量比例调整成功，modelId: {}, grayRatio: {}%, status: {}", 
                 dto.getModelId(), dto.getGrayRatio(), newStatus);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void rollbackModel(ModelRollbackDTO dto) {
        log.info("执行模型回滚，modelId: {}, targetStableModelId: {}", 
                 dto.getModelId(), dto.getTargetStableModelId());
        
        // 1. 查询需要回滚的模型
        ModelVersion currentModel = modelVersionMapper.selectById(dto.getModelId());
        if (currentModel == null) {
            throw new IllegalArgumentException("模型不存在，ID: " + dto.getModelId());
        }
        
        // 2. 将当前模型状态设为rollback，灰度比例归零
        int rows = modelVersionMapper.rollbackModel(dto.getModelId());
        if (rows == 0) {
            throw new RuntimeException("回滚操作失败");
        }
        
        // 3. 如果指定了目标稳定版本，激活它
        if (dto.getTargetStableModelId() != null) {
            ModelVersion targetModel = modelVersionMapper.selectById(dto.getTargetStableModelId());
            if (targetModel == null) {
                throw new IllegalArgumentException("目标稳定版本不存在，ID: " + dto.getTargetStableModelId());
            }
            
            // 先将同模型名称的其他生产版本降级
            LambdaQueryWrapper<ModelVersion> wrapper = new LambdaQueryWrapper<>();
            wrapper.eq(ModelVersion::getModelName, targetModel.getModelName())
                   .eq(ModelVersion::getStatus, "production")
                   .ne(ModelVersion::getModelId, dto.getTargetStableModelId());
            
            List<ModelVersion> oldProductionModels = modelVersionMapper.selectList(wrapper);
            for (ModelVersion oldModel : oldProductionModels) {
                modelVersionMapper.updateGrayRatio(oldModel.getModelId(), 0, "test");
            }
            
            // 激活目标版本为生产版本
            modelVersionMapper.activateAsProduction(dto.getTargetStableModelId());
            
            log.info("已激活目标版本为生产版本，targetModelId: {}", dto.getTargetStableModelId());
        } else {
            // 4. 未指定目标版本，自动查找上一个稳定版本
            LambdaQueryWrapper<ModelVersion> wrapper = new LambdaQueryWrapper<>();
            wrapper.eq(ModelVersion::getModelName, currentModel.getModelName())
                   .in(ModelVersion::getStatus, "production", "test")
                   .ne(ModelVersion::getModelId, dto.getModelId())
                   .orderByDesc(ModelVersion::getCreatedAt)
                   .last("LIMIT 1");
            
            ModelVersion stableModel = modelVersionMapper.selectOne(wrapper);
            if (stableModel != null) {
                // 先将其他生产版本降级
                LambdaQueryWrapper<ModelVersion> productionWrapper = new LambdaQueryWrapper<>();
                productionWrapper.eq(ModelVersion::getModelName, currentModel.getModelName())
                                .eq(ModelVersion::getStatus, "production");
                
                List<ModelVersion> oldProductions = modelVersionMapper.selectList(productionWrapper);
                for (ModelVersion oldModel : oldProductions) {
                    modelVersionMapper.updateGrayRatio(oldModel.getModelId(), 0, "test");
                }
                
                // 激活找到的稳定版本
                modelVersionMapper.activateAsProduction(stableModel.getModelId());
                log.info("自动激活稳定版本，stableModelId: {}", stableModel.getModelId());
            } else {
                log.warn("未找到可用的稳定版本，需要手动指定");
            }
        }
        
        // 5. TODO: 发布Redis Pub/Sub消息通知网关全量切流
        // redisTemplate.convertAndSend("model:rollback", 
        //     String.format("{\"modelId\":%d}", dto.getModelId()));
        
        log.info("模型回滚操作完成，modelId: {}", dto.getModelId());
    }
    
    /**
     * 将ModelVersion实体转换为VO
     */
    private ModelVersionVO convertToVO(ModelVersion model) {
        ModelVersionVO vo = new ModelVersionVO();
        vo.setModelId(model.getModelId());
        vo.setModelName(model.getModelName());
        vo.setVersion(model.getVersion());
        vo.setFileUrl(model.getFileUrl());
        vo.setStatus(model.getStatus());
        vo.setGrayRatio(model.getGrayRatio());
        vo.setCreatedAt(model.getCreatedAt());
        vo.setUpdatedAt(model.getUpdatedAt());
        
        // 反序列化metrics JSONB字段为Map
        if (model.getMetrics() != null && !model.getMetrics().isEmpty()) {
            try {
                Map<String, Object> metricsMap = objectMapper.readValue(
                    model.getMetrics(), 
                    new TypeReference<Map<String, Object>>() {}
                );
                vo.setMetrics(metricsMap);
            } catch (JsonProcessingException e) {
                log.error("反序列化metrics失败，modelId: {}", model.getModelId(), e);
                vo.setMetrics(new HashMap<>());
            }
        } else {
            vo.setMetrics(new HashMap<>());
        }
        
        return vo;
    }
    
    // ==================== 模型训练相关方法 ====================
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public Long triggerManualTraining(TrainingTriggerDTO dto, Long operatorId) {
        log.info("手动触发模型训练，modelName: {}, operatorId: {}", dto.getModelName(), operatorId);
        
        // 1. 创建训练任务记录
        ModelTrainingTask task = new ModelTrainingTask();
        task.setModelName(dto.getModelName());
        task.setTriggerType("manual");
        task.setStatus("pending");
        task.setProgress(0);
        task.setTrainingParams(dto.getTrainingParams());
        task.setOperatorId(operatorId);
        task.setCreatedAt(LocalDateTime.now());
        task.setUpdatedAt(LocalDateTime.now());
        
        modelTrainingTaskMapper.insert(task);
        
        log.info("训练任务创建成功，taskId: {}", task.getTaskId());
        
        // 2. TODO: 异步执行训练任务（实际项目中应使用线程池或消息队列）
        // asyncExecuteTraining(task.getTaskId());
        
        return task.getTaskId();
    }
    
    @Override
    public Page<TrainingTaskVO> getTrainingHistory(String modelName, String status, Integer pageNum, Integer pageSize) {
        log.info("查询训练任务历史，modelName: {}, status: {}, pageNum: {}, pageSize: {}", 
                 modelName, status, pageNum, pageSize);
        
        Page<ModelTrainingTask> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<ModelTrainingTask> wrapper = new LambdaQueryWrapper<>();
        
        if (modelName != null && !modelName.isEmpty()) {
            wrapper.eq(ModelTrainingTask::getModelName, modelName);
        }
        
        if (status != null && !status.isEmpty()) {
            wrapper.eq(ModelTrainingTask::getStatus, status);
        }
        
        wrapper.orderByDesc(ModelTrainingTask::getCreatedAt);
        
        Page<ModelTrainingTask> taskPage = modelTrainingTaskMapper.selectPage(page, wrapper);
        
        // 转换为VO
        Page<TrainingTaskVO> voPage = new Page<>();
        voPage.setCurrent(taskPage.getCurrent());
        voPage.setSize(taskPage.getSize());
        voPage.setTotal(taskPage.getTotal());
        
        List<TrainingTaskVO> voList = taskPage.getRecords().stream()
            .map(this::convertTaskToVO)
            .collect(Collectors.toList());
        
        voPage.setRecords(voList);
        
        log.info("查询完成，共 {} 条记录", voPage.getTotal());
        return voPage;
    }
    
    @Override
    public TrainingTaskVO getTrainingTaskDetail(Long taskId) {
        log.info("获取训练任务详情，taskId: {}", taskId);
        
        ModelTrainingTask task = modelTrainingTaskMapper.selectById(taskId);
        if (task == null) {
            throw new IllegalArgumentException("训练任务不存在，ID: " + taskId);
        }
        
        return convertTaskToVO(task);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void cancelTrainingTask(Long taskId) {
        log.info("取消训练任务，taskId: {}", taskId);
        
        ModelTrainingTask task = modelTrainingTaskMapper.selectById(taskId);
        if (task == null) {
            throw new IllegalArgumentException("训练任务不存在，ID: " + taskId);
        }
        
        if ("success".equals(task.getStatus()) || "failed".equals(task.getStatus())) {
            throw new IllegalArgumentException("任务已结束，无法取消");
        }
        
        LambdaUpdateWrapper<ModelTrainingTask> wrapper = new LambdaUpdateWrapper<>();
        wrapper.eq(ModelTrainingTask::getTaskId, taskId)
               .set(ModelTrainingTask::getStatus, "cancelled")
               .set(ModelTrainingTask::getEndTime, LocalDateTime.now())
               .set(ModelTrainingTask::getUpdatedAt, LocalDateTime.now());
        
        modelTrainingTaskMapper.update(null, wrapper);
        
        log.info("训练任务已取消，taskId: {}", taskId);
    }
    
    @Override
    public Page<TrainingScheduleVO> getTrainingSchedules(String modelName, Integer pageNum, Integer pageSize) {
        log.info("获取训练调度配置列表，modelName: {}, pageNum: {}, pageSize: {}", 
                 modelName, pageNum, pageSize);
        
        Page<ModelTrainingSchedule> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<ModelTrainingSchedule> wrapper = new LambdaQueryWrapper<>();
        
        if (modelName != null && !modelName.isEmpty()) {
            wrapper.eq(ModelTrainingSchedule::getModelName, modelName);
        }
        
        wrapper.orderByDesc(ModelTrainingSchedule::getCreatedAt);
        
        Page<ModelTrainingSchedule> schedulePage = modelTrainingScheduleMapper.selectPage(page, wrapper);
        
        // 转换为VO
        Page<TrainingScheduleVO> voPage = new Page<>();
        voPage.setCurrent(schedulePage.getCurrent());
        voPage.setSize(schedulePage.getSize());
        voPage.setTotal(schedulePage.getTotal());
        
        List<TrainingScheduleVO> voList = schedulePage.getRecords().stream()
            .map(this::convertScheduleToVO)
            .collect(Collectors.toList());
        
        voPage.setRecords(voList);
        
        log.info("查询完成，共 {} 条记录", voPage.getTotal());
        return voPage;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void saveOrUpdateTrainingSchedule(TrainingScheduleDTO dto) {
        log.info("保存或更新训练调度配置，scheduleId: {}, modelName: {}", 
                 dto.getScheduleId(), dto.getModelName());
        
        if (dto.getScheduleId() != null) {
            // 更新
            ModelTrainingSchedule schedule = modelTrainingScheduleMapper.selectById(dto.getScheduleId());
            if (schedule == null) {
                throw new IllegalArgumentException("调度配置不存在，ID: " + dto.getScheduleId());
            }
            
            schedule.setModelName(dto.getModelName());
            schedule.setCronExpression(dto.getCronExpression());
            if (dto.getIsActive() != null) {
                schedule.setIsActive(dto.getIsActive());
            }
            schedule.setTrainingParams(dto.getTrainingParams());
            schedule.setDescription(dto.getDescription());
            schedule.setUpdatedAt(LocalDateTime.now());
            
            modelTrainingScheduleMapper.updateById(schedule);
            log.info("调度配置更新成功，scheduleId: {}", dto.getScheduleId());
        } else {
            // 新增
            ModelTrainingSchedule schedule = new ModelTrainingSchedule();
            schedule.setModelName(dto.getModelName());
            schedule.setCronExpression(dto.getCronExpression());
            schedule.setIsActive(dto.getIsActive() != null ? dto.getIsActive() : false);
            schedule.setTrainingParams(dto.getTrainingParams());
            schedule.setDescription(dto.getDescription());
            schedule.setCreatedAt(LocalDateTime.now());
            schedule.setUpdatedAt(LocalDateTime.now());
            
            modelTrainingScheduleMapper.insert(schedule);
            log.info("调度配置创建成功，scheduleId: {}", schedule.getScheduleId());
        }
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void toggleTrainingSchedule(Long scheduleId, Boolean isActive) {
        log.info("启用/禁用训练调度，scheduleId: {}, isActive: {}", scheduleId, isActive);
        
        ModelTrainingSchedule schedule = modelTrainingScheduleMapper.selectById(scheduleId);
        if (schedule == null) {
            throw new IllegalArgumentException("调度配置不存在，ID: " + scheduleId);
        }
        
        LambdaUpdateWrapper<ModelTrainingSchedule> wrapper = new LambdaUpdateWrapper<>();
        wrapper.eq(ModelTrainingSchedule::getScheduleId, scheduleId)
               .set(ModelTrainingSchedule::getIsActive, isActive)
               .set(ModelTrainingSchedule::getUpdatedAt, LocalDateTime.now());
        
        modelTrainingScheduleMapper.update(null, wrapper);
        
        log.info("调度配置状态更新成功，scheduleId: {}, isActive: {}", scheduleId, isActive);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteTrainingSchedule(Long scheduleId) {
        log.info("删除训练调度配置，scheduleId: {}", scheduleId);
        
        ModelTrainingSchedule schedule = modelTrainingScheduleMapper.selectById(scheduleId);
        if (schedule == null) {
            throw new IllegalArgumentException("调度配置不存在，ID: " + scheduleId);
        }
        
        modelTrainingScheduleMapper.deleteById(scheduleId);
        
        log.info("调度配置删除成功，scheduleId: {}", scheduleId);
    }
    
    /**
     * 将ModelTrainingTask实体转换为VO
     */
    private TrainingTaskVO convertTaskToVO(ModelTrainingTask task) {
        TrainingTaskVO vo = new TrainingTaskVO();
        vo.setTaskId(task.getTaskId());
        vo.setModelName(task.getModelName());
        vo.setTriggerType(task.getTriggerType());
        vo.setTriggerTypeDesc(getTriggerTypeDesc(task.getTriggerType()));
        vo.setStatus(task.getStatus());
        vo.setStatusDesc(getStatusDesc(task.getStatus()));
        vo.setProgress(task.getProgress());
        vo.setStartTime(task.getStartTime());
        vo.setEndTime(task.getEndTime());
        vo.setDurationSeconds(task.getDurationSeconds());
        vo.setDurationDesc(formatDuration(task.getDurationSeconds()));
        vo.setErrorMessage(task.getErrorMessage());
        vo.setOperatorId(task.getOperatorId());
        vo.setCreatedAt(task.getCreatedAt());
        
        // TODO: 根据operatorId查询操作人姓名
        
        return vo;
    }
    
    /**
     * 将ModelTrainingSchedule实体转换为VO
     */
    private TrainingScheduleVO convertScheduleToVO(ModelTrainingSchedule schedule) {
        TrainingScheduleVO vo = new TrainingScheduleVO();
        vo.setScheduleId(schedule.getScheduleId());
        vo.setModelName(schedule.getModelName());
        vo.setCronExpression(schedule.getCronExpression());
        vo.setCronDescription(parseCronExpression(schedule.getCronExpression()));
        vo.setIsActive(schedule.getIsActive());
        vo.setLastRunTime(schedule.getLastRunTime());
        vo.setNextRunTime(schedule.getNextRunTime());
        vo.setDescription(schedule.getDescription());
        vo.setCreatedAt(schedule.getCreatedAt());
        vo.setUpdatedAt(schedule.getUpdatedAt());
        
        return vo;
    }
    
    /**
     * 获取触发类型描述
     */
    private String getTriggerTypeDesc(String triggerType) {
        switch (triggerType) {
            case "manual": return "手动触发";
            case "scheduled": return "定时调度";
            case "auto": return "自动触发";
            default: return triggerType;
        }
    }
    
    /**
     * 获取状态描述
     */
    private String getStatusDesc(String status) {
        switch (status) {
            case "pending": return "等待中";
            case "running": return "训练中";
            case "success": return "训练成功";
            case "failed": return "训练失败";
            case "cancelled": return "已取消";
            default: return status;
        }
    }
    
    /**
     * 格式化耗时
     */
    private String formatDuration(Integer seconds) {
        if (seconds == null || seconds <= 0) {
            return "-";
        }
        
        if (seconds < 60) {
            return seconds + "秒";
        } else if (seconds < 3600) {
            return (seconds / 60) + "分" + (seconds % 60) + "秒";
        } else {
            return (seconds / 3600) + "小时" + ((seconds % 3600) / 60) + "分";
        }
    }
    
    /**
     * 解析Cron表达式为可读描述
     */
    private String parseCronExpression(String cronExpression) {
        if (cronExpression == null || cronExpression.isEmpty()) {
            return "";
        }
        
        // 简化解析，实际项目可使用专业的Cron解析库
        String[] parts = cronExpression.split("\\s+");
        if (parts.length < 6) {
            return cronExpression;
        }
        
        try {
            String second = parts[0];
            String minute = parts[1];
            String hour = parts[2];
            String dayOfMonth = parts[3];
            String month = parts[4];
            String dayOfWeek = parts[5];
            
            StringBuilder desc = new StringBuilder();
            
            if (!"*".equals(dayOfWeek)) {
                // 每周执行
                String weekDay = switch (dayOfWeek) {
                    case "1" -> "周一";
                    case "2" -> "周二";
                    case "3" -> "周三";
                    case "4" -> "周四";
                    case "5" -> "周五";
                    case "6" -> "周六";
                    case "7", "0" -> "周日";
                    default -> dayOfWeek;
                };
                desc.append("每").append(weekDay);
            } else if (!"*".equals(dayOfMonth)) {
                // 每月执行
                desc.append("每月").append(dayOfMonth).append("号");
            } else {
                desc.append("每天");
            }
            
            if (!"*".equals(hour)) {
                desc.append(hour).append("点");
            }
            
            if (!"*".equals(minute)) {
                desc.append(minute).append("分");
            }
            
            desc.append("执行");
            
            return desc.toString();
        } catch (Exception e) {
            return cronExpression;
        }
    }
}
