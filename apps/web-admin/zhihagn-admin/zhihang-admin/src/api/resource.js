import request from '@/utils/request';

/**
 * 分页查询微课资源列表
 */
export function getResourceList(params) {
  return request({
    url: '/admin/resource/list',
    method: 'get',
    params
  });
}

/**
 * 获取资源详情
 */
export function getResourceDetail(id) {
  return request({
    url: `/admin/resource/${id}`,
    method: 'get'
  });
}

/**
 * 新增微课资源
 */
export function addResource(data) {
  return request({
    url: '/admin/resource',
    method: 'post',
    data
  });
}

/**
 * 更新微课资源
 */
export function updateResource(id, data) {
  return request({
    url: `/admin/resource/${id}`,
    method: 'put',
    data
  });
}

/**
 * 删除微课资源
 */
export function deleteResource(id) {
  return request({
    url: `/admin/resource/${id}`,
    method: 'delete'
  });
}

/**
 * 获取学生能力软肋分析（按高校/专业分组）
 */
export function getStudentWeakness(params) {
  return request({
    url: '/admin/resource/student-weakness',
    method: 'get',
    params
  });
}

/**
 * 批量分配微课任务至学生
 */
export function assignMicroCourses(data) {
  return request({
    url: '/admin/resource/assign',
    method: 'post',
    data
  });
}

/**
 * 获取所有标签列表
 */
export function getTags() {
  return request({
    url: '/admin/resource/tags',
    method: 'get'
  });
}

/**
 * 批量更新资源推荐顺序（拖拽排序）
 */
export function batchUpdateSortOrder(resourceIds) {
  return request({
    url: '/admin/resource/sort-order/batch',
    method: 'post',
    data: resourceIds
  });
}

/**
 * 更新单个资源推荐顺序
 */
export function updateResourceSortOrder(id, sortOrder) {
  return request({
    url: `/admin/resource/${id}/sort-order`,
    method: 'put',
    params: { sortOrder }
  });
}
