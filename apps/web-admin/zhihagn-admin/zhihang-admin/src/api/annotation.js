import request from '@/utils/request';

/**
 * 获取标注任务列表
 */
export function getAnnotationTaskList(params) {
  return request({
    url: '/admin/ai/annotation/task/list',
    method: 'get',
    params
  });
}

/**
 * 获取标注任务详情
 */
export function getAnnotationTaskDetail(taskId) {
  return request({
    url: `/admin/ai/annotation/task/detail/${taskId}`,
    method: 'get'
  });
}

/**
 * 重新指派标注任务
 */
export function reassignAnnotationTask(data) {
  return request({
    url: '/admin/ai/annotation/task/reassign',
    method: 'post',
    data
  });
}

/**
 * 创建标注任务
 */
export function createAnnotationTask(data) {
  return request({
    url: '/admin/ai/annotation/task/create',
    method: 'post',
    data
  });
}

/**
 * 获取HR用户列表
 */
export function getHRList() {
  return request({
    url: '/admin/ai/annotation/task/hr-list',
    method: 'get'
  });
}

/**
 * 提交标注结果
 */
export function submitAnnotation(data) {
  return request({
    url: '/admin/ai/annotation/task/submit',
    method: 'post',
    data
  });
}

/**
 * 获取待标注的QA列表
 */
export function getPendingAnnotations(params) {
  return request({
    url: '/admin/ai/annotation/pending/list',
    method: 'get',
    params
  });
}
