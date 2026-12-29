import request from '@/utils/request';

/**
 * 分页查询资讯列表
 */
export function getNewsList(params) {
  return request({
    url: '/admin/news/list',
    method: 'get',
    params
  });
}

/**
 * 获取资讯详情
 */
export function getNewsDetail(id) {
  return request({
    url: `/admin/news/${id}`,
    method: 'get'
  });
}

/**
 * 新增资讯
 */
export function addNews(data) {
  return request({
    url: '/admin/news',
    method: 'post',
    data
  });
}

/**
 * 更新资讯
 */
export function updateNews(id, data) {
  return request({
    url: `/admin/news/${id}`,
    method: 'put',
    data
  });
}

/**
 * 删除资讯
 */
export function deleteNews(id) {
  return request({
    url: `/admin/news/${id}`,
    method: 'delete'
  });
}

/**
 * 发布资讯（立即发布）
 */
export function publishNews(id) {
  return request({
    url: `/admin/news/${id}/publish`,
    method: 'post'
  });
}

/**
 * 定时发布资讯
 */
export function schedulePublish(id, publishTime) {
  return request({
    url: `/admin/news/${id}/schedule`,
    method: 'post',
    data: { publishTime }
  });
}

/**
 * 下架资讯
 */
export function offlineNews(id) {
  return request({
    url: `/admin/news/${id}/offline`,
    method: 'post'
  });
}

/**
 * 批量推送至求职者仪表盘
 */
export function batchPushToSeekers(ids) {
  return request({
    url: '/admin/news/batch-push',
    method: 'post',
    data: { ids }
  });
}
