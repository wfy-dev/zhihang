import request from '@/utils/request';

/**
 * 获取人机评分偏差统计
 * 返回今日AI面试场次、平均偏差率、待标注数等核心指标
 * @param {object} params 查询参数
 * @param {string} params.startTime - 开始时间（YYYY-MM-DD HH:mm:ss）
 * @param {string} params.endTime - 结束时间（YYYY-MM-DD HH:mm:ss）
 */
export function getDeviationStats(params) {
  console.log('🔍 请求偏差统计，参数:', params);
  return request({
    url: '/admin/ai/quality/deviation-stats',
    method: 'get',
    params
  }).then(res => {
    console.log('✅ 偏差统计响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 偏差统计请求失败:', err);
    throw err;
  });
}

/**
 * 分页查询面试会话列表
 * 支持按时间范围、偏差阈值、标注状态筛选
 * @param {object} data 请求体
 * @param {number} data.pageNum - 页码
 * @param {number} data.pageSize - 每页条数
 * @param {string} data.startTime - 开始时间
 * @param {string} data.endTime - 结束时间
 * @param {number} data.deviationThreshold - 偏差率阈值
 * @param {string} data.annotationStatus - 标注状态（pending/completed）
 */
export function getInterviewSessions(data) {
  console.log('🔍 请求面试会话列表，参数:', data);
  return request({
    url: '/admin/ai/quality/sessions/list',
    method: 'post',
    data
  }).then(res => {
    console.log('✅ 面试会话列表响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 面试会话列表请求失败:', err);
    throw err;
  });
}

/**
 * 指派标注任务给HR
 * 管理员选择需要标注的面试会话和负责标注的HR
 * @param {object} data 请求体
 * @param {number} data.sessionId - 面试会话ID
 * @param {number} data.hrId - HR用户ID
 * @param {string} data.instruction - 标注说明
 */
export function assignAnnotationTask(data) {
  console.log('🔍 提交指派标注任务，参数:', data);
  return request({
    url: '/admin/ai/quality/assign-annotation',
    method: 'post',
    data
  }).then(res => {
    console.log('✅ 指派标注任务响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 指派标注任务失败:', err);
    throw err;
  });
}

/**
 * 获取HR列表
 * 用于指派标注任务时选择HR
 */
export function getHRList() {
  console.log('🔍 请求HR列表');
  return request({
    url: '/admin/ai/quality/hr-list',
    method: 'get'
  }).then(res => {
    console.log('✅ HR列表响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ HR列表请求失败:', err);
    throw err;
  });
}
