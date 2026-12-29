import request from '@/utils/request';

/**
 * 分页查询面经列表
 */
export function getExperienceList(params) {
  return request({
    url: '/admin/experience/list',
    method: 'get',
    params
  });
}

/**
 * 获取面经详情
 */
export function getExperienceDetail(id) {
  return request({
    url: `/admin/experience/${id}`,
    method: 'get'
  });
}

/**
 * 审核通过面经
 */
export function approveExperience(id) {
  return request({
    url: `/admin/experience/${id}/approve`,
    method: 'post'
  });
}

/**
 * 拒绝面经
 */
export function rejectExperience(id, reason) {
  return request({
    url: `/admin/experience/${id}/reject`,
    method: 'post',
    data: { reason }
  });
}

/**
 * 删除/下架面经
 */
export function deleteExperience(id) {
  return request({
    url: `/admin/experience/${id}`,
    method: 'delete'
  });
}

/**
 * 设置精华置顶
 */
export function setEssence(id, data) {
  return request({
    url: `/admin/experience/${id}/essence`,
    method: 'post',
    data
  });
}

/**
 * 取消精华置顶
 */
export function cancelEssence(id) {
  return request({
    url: `/admin/experience/${id}/essence`,
    method: 'delete'
  });
}
