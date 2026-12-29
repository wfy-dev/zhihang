import request from '@/utils/request';

/**
 * 分页查询题库列表
 */
export function getQuestionList(params) {
  return request({
    url: '/admin/question/list',
    method: 'get',
    params
  });
}

/**
 * 获取题目详情
 */
export function getQuestionDetail(id) {
  return request({
    url: `/admin/question/${id}`,
    method: 'get'
  });
}

/**
 * 新增题目
 */
export function addQuestion(data) {
  return request({
    url: '/admin/question',
    method: 'post',
    data
  });
}

/**
 * 更新题目
 */
export function updateQuestion(id, data) {
  return request({
    url: `/admin/question/${id}`,
    method: 'put',
    data
  });
}

/**
 * 删除题目
 */
export function deleteQuestion(id) {
  return request({
    url: `/admin/question/${id}`,
    method: 'delete'
  });
}

/**
 * 批量删除题目
 */
export function batchDeleteQuestions(ids) {
  return request({
    url: '/admin/question/batch',
    method: 'delete',
    data: { ids }
  });
}

/**
 * 获取所有分类列表
 */
export function getCategories() {
  return request({
    url: '/admin/question/categories',
    method: 'get'
  });
}
