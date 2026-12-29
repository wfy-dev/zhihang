import request from '@/utils/request';

/**
 * 查询模型版本列表
 */
export function getModelVersions(params) {
  return request({
    url: '/admin/model/versions/list',
    method: 'get',
    params
  });
}

/**
 * 调整灰度流量比例
 */
export function adjustGrayRatio(data) {
  return request({
    url: '/admin/model/gray-ratio/adjust',
    method: 'post',
    data
  });
}

/**
 * 一键回滚模型
 */
export function rollbackModel(data) {
  return request({
    url: '/admin/model/rollback',
    method: 'post',
    data
  });
}

// ==================== 模型训练相关接口 ====================

/**
 * 手动触发模型训练
 */
export function triggerManualTraining(data) {
  return request({
    url: '/admin/model/train/trigger',
    method: 'post',
    data
  });
}

/**
 * 查询训练任务历史
 */
export function getTrainingHistory(params) {
  return request({
    url: '/admin/model/train/history',
    method: 'get',
    params
  });
}

/**
 * 获取训练任务详情
 */
export function getTrainingTaskDetail(taskId) {
  return request({
    url: `/admin/model/train/detail/${taskId}`,
    method: 'get'
  });
}

/**
 * 取消训练任务
 */
export function cancelTrainingTask(taskId) {
  return request({
    url: `/admin/model/train/cancel/${taskId}`,
    method: 'post'
  });
}

/**
 * 获取训练调度配置列表
 */
export function getTrainingSchedules(params) {
  return request({
    url: '/admin/model/train/schedule/list',
    method: 'get',
    params
  });
}

/**
 * 保存训练调度配置
 */
export function saveTrainingSchedule(data) {
  return request({
    url: '/admin/model/train/schedule/save',
    method: 'post',
    data
  });
}

/**
 * 启用/禁用训练调度
 */
export function toggleTrainingSchedule(data) {
  return request({
    url: '/admin/model/train/schedule/toggle',
    method: 'post',
    params: data
  });
}

/**
 * 删除训练调度配置
 */
export function deleteTrainingSchedule(scheduleId) {
  return request({
    url: `/admin/model/train/schedule/delete/${scheduleId}`,
    method: 'delete'
  });
}
