import request from '@/utils/request';

/**
 * 获取面试监控统计数据
 */
export function getInterviewMonitorStats(params) {
  return request({
    url: '/admin/ai/interview/monitor/stats',
    method: 'get',
    params
  });
}

/**
 * 获取面试监控列表
 */
export function getInterviewMonitorList(params) {
  return request({
    url: '/admin/ai/interview/monitor/list',
    method: 'get',
    params
  });
}

/**
 * 获取面试详情
 */
export function getInterviewDetail(sessionId) {
  return request({
    url: `/admin/ai/interview/detail/${sessionId}`,
    method: 'get'
  });
}
