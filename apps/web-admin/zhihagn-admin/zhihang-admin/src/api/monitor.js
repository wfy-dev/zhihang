import request from '@/utils/request';

/**
 * 获取市场监控预警列表（动态预警指挥大盘）
 * 支持多维度筛选、分页查询
 * @param {object} params 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.level - 预警级别（P0/P1/P2）
 * @param {string} params.status - 预警状态（active/resolved/acknowledged）
 * @param {string} params.subjectType - 涉事主体类型（company/hr/ip）
 * @param {string} params.startTime - 开始时间（ISO 8601）
 * @param {string} params.endTime - 结束时间（ISO 8601）
 * @param {string} params.keyword - 关键词搜索（预警ID/主体名称/规则名称）
 */
export function getMonitorAlertList(params) {
  return request({
    url: '/admin/market/alerts',
    method: 'post',
    data: {
      ...params,
      level: params?.level || params?.severity || undefined,
      severity: undefined
    }
  });
}

/**
 * 获取市场监控统计指标
 * 返回今日拦截次数、当前高危IP数、恶意刷屏账号数等核心指标
 */
export function getMonitorStatistics() {
  return request({
    url: '/admin/market/statistics',
    method: 'get'
  });
}

/**
 * 批量断流/封禁操作（一键批量秒杀）
 * 对多个预警主体执行紧急风控措施
 * @param {object} data 请求体
 * @param {Array<number>} data.alertIds - 预警ID数组
 * @param {string} data.action - 操作类型（block/ban/ignore）
 * @param {string} data.reason - 操作原因
 */
export function batchBlockAlerts(data) {
  return request({
    url: '/admin/market/block',
    method: 'post',
    data: data
  });
}

/**
 * 立即断流（单条预警紧急处理）
 * 对单个预警主体执行即时阻断
 * @param {object} data 请求体
 * @param {number} data.alertId - 预警ID
 * @param {string} data.reason - 断流原因
 */
export function immediateBlockAlert(data) {
  return request({
    url: '/admin/market/block',
    method: 'post',
    data: {
      alertIds: [data.alertId],
      userIds: data.userId ? [data.userId] : undefined,
      reason: data.reason || '管理员立即断流操作'
    }
  });
}

/**
 * 标记为误报（单条预警处理）
 * 将预警标记为误报并忽略
 * @param {object} data 请求体
 * @param {number} data.alertId - 预警ID
 * @param {string} data.reason - 误报原因说明
 */
export function markAsFalsePositive(data) {
  return request({
    url: '/admin/market/alert/resolve',
    method: 'post',
    data: {
      alertId: data.alertId,
      status: 'acknowledged',
      remark: data.reason || '误报'
    }
  });
}

/**
 * 撤销封禁/重新打开预警
 */
export function revokeBlockAlert(data) {
  return request({
    url: '/admin/market/alert/resolve',
    method: 'post',
    data: {
      alertId: data.alertId,
      status: 'active',
      clearSoftBan: Boolean(data.userId),
      userId: data.userId,
      remark: data.reason || '管理员撤销封禁，重新打开预警'
    }
  });
}

/**
 * 获取预警详情
 * 查看预警的完整证据链和上下文信息
 * @param {number} alertId - 预警ID
 */
export function getAlertDetail(alertId) {
  return request({
    url: `/admin/market/alert/${alertId}`,
    method: 'get'
  });
}
