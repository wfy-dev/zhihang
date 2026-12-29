import request from '@/utils/request';

/**
 * 分页查询操作日志列表
 */
export function getOperationLogList(params) {
  return request({
    url: '/admin/ops/logs',
    method: 'get',
    params
  });
}

/**
 * 获取操作日志详情
 */
export function getOperationLogDetail(id) {
  return request({
    url: `/admin/ops/logs/${id}`,
    method: 'get'
  });
}

/**
 * 导出操作日志（Excel）
 */
export function exportOperationLogs(params) {
  return request({
    url: '/admin/ops/logs/export',
    method: 'get',
    params,
    responseType: 'blob'
  });
}

/**
 * 获取所有操作类型列表
 */
export function getOperationTypes() {
  return request({
    url: '/admin/ops/logs/types',
    method: 'get'
  });
}

/**
 * 获取所有模块列表
 */
export function getModules() {
  return request({
    url: '/admin/ops/logs/modules',
    method: 'get'
  });
}
