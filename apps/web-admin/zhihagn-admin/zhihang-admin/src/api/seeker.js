import request from '@/utils/request';

/**
 * 获取求职者分页列表（大盘多条件检索）
 * @param {object} params 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.username - 用户名/真实姓名（模糊搜索）
 * @param {string} params.school - 毕业高校名称
 * @param {string} params.education - 最高学历（Bachelor/Master/PhD）
 * @param {string} params.status - 账户状态（active/frozen/banned/deleted）
 * @param {string} params.startTime - 注册时间起始（ISO 8601）
 * @param {string} params.endTime - 注册时间结束（ISO 8601）
 * @param {string} params.activityLevel - 活跃度等级（low/medium/high）
 * @param {number} params.minBehaviorCount - 最小行为次数
 */
export function getSeekerPage(params) {
  return request({
    url: '/admin/seeker-monitor/list',
    method: 'post',
    data: params
  });
}

/**
 * 获取求职者详情
 * @param {number} userId 用户ID
 */
export function getSeekerDetail(userId) {
  return request({
    url: `/admin/seeker-monitor/detail/${userId}`,
    method: 'get'
  });
}

/**
 * 获取求职者行为时间线
 * @param {number} userId 用户ID
 */
export function getSeekerTimeline(userId) {
  return request({
    url: `/admin/seeker-monitor/timeline/${userId}`,
    method: 'get'
  });
}

/**
 * 获取求职者活跃度
 * @param {number} userId 用户ID
 */
export function getSeekerActivity(userId) {
  return request({
    url: `/admin/seeker-monitor/activity/${userId}`,
    method: 'get'
  });
}

/**
 * 求职者风控状态人工断路器接口（一键联动）
 * 处理冻结/解封/注销等高危风控状态流转
 * @param {object} data 请求体
 * @param {number} data.userId - 用户ID
 * @param {string} data.action - 操作类型（freeze/unfreeze/delete）
 * @param {string} data.reason - 操作原因
 * @param {string} data.frozenExpire - 冻结到期时间（ISO 8601格式，仅freeze时需要）
 */
export function changeAccountStatus(data) {
  return request({
    url: '/admin/seeker-monitor/status',
    method: 'post',
    data: data
  });
}

/**
 * 检测求职者异常行为
 * @param {number} userId 用户ID
 */
export function detectAbnormalBehavior(userId) {
  return request({
    url: `/admin/seeker-monitor/detect/${userId}`,
    method: 'post'
  });
}

/**
 * 触发自动解封检查
 * 扫描所有冻结到期时间已过的账号并自动解封
 */
export function triggerAutoUnfreeze() {
  return request({
    url: '/admin/seeker-monitor/auto-unfreeze',
    method: 'post'
  });
}

/**
 * 获取求职者操作日志
 * @param {number} userId 用户ID
 */
export function getSeekerOperationLogs(userId) {
  return request({
    url: `/admin/ops/logs/target/user/${userId}`,
    method: 'get'
  });
}
