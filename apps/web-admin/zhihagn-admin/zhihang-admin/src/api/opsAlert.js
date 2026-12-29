import request from '@/utils/request';

/**
 * 获取告警列表(分页)
 * @param {Object} params - 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.level - 告警级别(P0/P1/P2/P3)
 * @param {string} params.status - 告警状态(active/acknowledged/resolved)
 * @param {string} params.source - 告警来源
 * @param {string} params.serviceName - 服务名称
 */
export function getAlertList(params) {
  return request({
    url: '/admin/ops/alerts/list',
    method: 'post',
    data: params
  });
}

/**
 * 获取告警详情
 * @param {number} alertId - 告警ID
 */
export function getAlertDetail(alertId) {
  return request({
    url: `/admin/ops/alerts/${alertId}`,
    method: 'get'
  });
}

/**
 * 指派告警给运维人员
 * @param {Object} data - 指派参数
 * @param {number} data.alertId - 告警ID
 * @param {number} data.handlerId - 处理人ID
 */
export function assignAlert(data) {
  return request({
    url: '/admin/ops/alerts/assign',
    method: 'post',
    data
  });
}

/**
 * 确认告警(开始处理)
 * @param {number} alertId - 告警ID
 */
export function acknowledgeAlert(alertId) {
  return request({
    url: `/admin/ops/alerts/${alertId}/acknowledge`,
    method: 'post'
  });
}

/**
 * 解决告警
 * @param {Object} data - 解决参数
 * @param {number} data.alertId - 告警ID
 * @param {string} data.resolveNote - 处理备注
 */
export function resolveAlert(data) {
  return request({
    url: '/admin/ops/alerts/resolve',
    method: 'post',
    data
  });
}

/**
 * 批量处理告警
 * @param {Object} data - 批量处理参数
 * @param {Array} data.alertIds - 告警ID列表
 * @param {string} data.action - 操作类型(acknowledge/resolve)
 * @param {string} data.resolveNote - 处理备注
 */
export function batchProcessAlerts(data) {
  return request({
    url: '/admin/ops/alerts/batch-process',
    method: 'post',
    data
  });
}

/**
 * 获取微服务指标列表
 * @param {Object} params - 查询参数
 * @param {string} params.serviceName - 服务名称
 * @param {string} params.timeRange - 时间范围(1h/6h/24h/7d)
 */
export function getServiceMetrics(params) {
  return request({
    url: '/admin/ops/metrics/list',
    method: 'get',
    params
  });
}

/**
 * 获取微服务指标趋势
 * @param {Object} params - 查询参数
 * @param {string} params.serviceName - 服务名称
 * @param {string} params.metricType - 指标类型(cpu/memory/disk/qps/response_time/error_rate)
 * @param {string} params.timeRange - 时间范围(1h/6h/24h/7d)
 */
export function getServiceMetricsTrend(params) {
  return request({
    url: '/admin/ops/metrics/trend',
    method: 'get',
    params
  });
}

/**
 * 获取服务健康状态概览
 */
export function getServiceHealthOverview() {
  return request({
    url: '/admin/ops/metrics/health-overview',
    method: 'get'
  });
}

/**
 * 获取备份列表
 * @param {Object} params - 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.backupType - 备份类型(full/incremental)
 * @param {string} params.storageType - 存储类型(hot/cold)
 * @param {string} params.status - 备份状态
 */
export function getBackupList(params) {
  return request({
    url: '/admin/ops/backups/list',
    method: 'post',
    data: params
  });
}

/**
 * 创建备份任务
 * @param {Object} data - 备份参数
 * @param {string} data.backupName - 备份名称
 * @param {string} data.backupType - 备份类型(full/incremental)
 * @param {string} data.storageType - 存储类型(hot/cold)
 * @param {string} data.backupScope - 备份范围(database/file/config)
 * @param {number} data.retentionDays - 保留天数
 */
export function createBackup(data) {
  return request({
    url: '/admin/ops/backups/create',
    method: 'post',
    data
  });
}

/**
 * 恢复备份
 * @param {Object} data - 恢复参数
 * @param {number} data.backupId - 备份ID
 * @param {boolean} data.confirmOverwrite - 是否确认覆盖现有数据
 */
export function restoreBackup(data) {
  return request({
    url: '/admin/ops/backups/restore',
    method: 'post',
    data
  });
}

/**
 * 删除备份
 * @param {number} backupId - 备份ID
 */
export function deleteBackup(backupId) {
  return request({
    url: `/admin/ops/backups/${backupId}`,
    method: 'delete'
  });
}

/**
 * 获取备份统计信息
 */
export function getBackupStatistics() {
  return request({
    url: '/admin/ops/backups/statistics',
    method: 'get'
  });
}

/**
 * 获取运维人员列表(用于指派)
 */
export function getOpsPersonnel() {
  return request({
    url: '/admin/ops/personnel',
    method: 'get'
  });
}

// ==================== 备份恢复测试相关接口 ====================

/**
 * 获取备份恢复测试列表
 * @param {Object} params - 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.testType - 测试类型(auto/manual/scheduled)
 * @param {string} params.testStatus - 测试状态(pending/running/success/failed/cancelled)
 * @param {number} params.backupId - 关联备份ID
 * @param {boolean} params.dataIntegrityCheck - 数据完整性检查是否通过
 * @param {boolean} params.checksumMatch - 校验和是否匹配
 */
export function getBackupTestList(params) {
  return request({
    url: '/admin/ops/backup-tests/list',
    method: 'post',
    data: params
  });
}

/**
 * 获取备份恢复测试详情
 * @param {number} testId - 测试ID
 */
export function getBackupTestDetail(testId) {
  return request({
    url: `/admin/ops/backup-tests/${testId}`,
    method: 'get'
  });
}

/**
 * 手动触发备份恢复测试
 * @param {number} backupId - 备份ID
 */
export function triggerManualTest(backupId) {
  return request({
    url: '/admin/ops/backup-tests/trigger',
    method: 'post',
    params: { backupId }
  });
}

/**
 * 取消备份恢复测试
 * @param {number} testId - 测试ID
 */
export function cancelBackupTest(testId) {
  return request({
    url: `/admin/ops/backup-tests/${testId}/cancel`,
    method: 'post'
  });
}

/**
 * 获取备份恢复测试统计信息
 */
export function getBackupTestStatistics() {
  return request({
    url: '/admin/ops/backup-tests/statistics',
    method: 'get'
  });
}

/**
 * 获取调度配置列表
 */
export function getBackupTestSchedules() {
  return request({
    url: '/admin/ops/backup-test-schedules',
    method: 'get'
  });
}

/**
 * 更新调度配置
 * @param {Object} data - 调度配置
 */
export function updateBackupTestSchedule(data) {
  return request({
    url: '/admin/ops/backup-test-schedules',
    method: 'put',
    data
  });
}

/**
 * 启用/禁用调度配置
 * @param {number} scheduleId - 调度ID
 * @param {boolean} isActive - 是否启用
 */
export function toggleBackupTestSchedule(scheduleId, isActive) {
  return request({
    url: `/admin/ops/backup-test-schedules/${scheduleId}/toggle`,
    method: 'put',
    params: { isActive }
  });
}
