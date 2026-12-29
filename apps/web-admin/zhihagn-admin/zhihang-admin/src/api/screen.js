import request from '@/utils/request';

/**
 * 获取运营数据大屏真实聚合数据
 */
export function getViewScreenData() {
  return request({
    url: '/admin/screen/view',
    method: 'get'
  });
}

/**
 * 获取安全监控大屏真实聚合数据
 */
export function getSecurityScreenData() {
  return request({
    url: '/admin/screen/security',
    method: 'get'
  });
}

/**
 * 获取用户分析大屏真实聚合数据
 */
export function getAnalyticsScreenData() {
  return request({
    url: '/admin/screen/analytics',
    method: 'get'
  });
}
