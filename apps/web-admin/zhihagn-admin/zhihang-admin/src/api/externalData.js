import request from '@/utils/request'

/**
 * 就业人员基础台账（Record1）API
 */

// 导入CSV文件
export function importRecord1(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/admin/external-data/record1/import',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 分页查询
export function getRecord1List(params) {
  return request({
    url: '/admin/external-data/record1/list',
    method: 'get',
    params
  })
}

// 匹配系统用户
export function matchRecord1Users() {
  return request({
    url: '/admin/external-data/record1/match-users',
    method: 'post'
  })
}

/**
 * 就业人员详细服务台账（Record2）API
 */

// 导入CSV文件
export function importRecord2(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/admin/external-data/record2/import',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 分页查询
export function getRecord2List(params) {
  return request({
    url: '/admin/external-data/record2/list',
    method: 'get',
    params
  })
}

// 匹配系统用户
export function matchRecord2Users() {
  return request({
    url: '/admin/external-data/record2/match-users',
    method: 'post'
  })
}

/**
 * 外部数据统计API
 */

// 获取Record1统计概览
export function getRecord1Statistics() {
  return request({
    url: '/admin/external-data/statistics/record1/overview',
    method: 'get'
  })
}

// 获取Record2统计概览
export function getRecord2Statistics() {
  return request({
    url: '/admin/external-data/statistics/record2/overview',
    method: 'get'
  })
}

// 获取综合统计概览
export function getOverallStatistics() {
  return request({
    url: '/admin/external-data/statistics/overview',
    method: 'get'
  })
}

// 获取核心KPI指标
export function getCoreKPI() {
  return request({
    url: '/admin/external-data/statistics/kpi',
    method: 'get'
  })
}

// 获取劳动力结构分析
export function getLaborStructureAnalysis() {
  return request({
    url: '/admin/external-data/statistics/labor-structure',
    method: 'get'
  })
}

// 获取就业质量分析
export function getEmploymentQualityAnalysis() {
  return request({
    url: '/admin/external-data/statistics/employment-quality',
    method: 'get'
  })
}

// 获取重点群体监测
export function getKeyGroupsMonitoring() {
  return request({
    url: '/admin/external-data/statistics/key-groups',
    method: 'get'
  })
}

// 获取求职意向匹配
export function getJobIntentionMatching() {
  return request({
    url: '/admin/external-data/statistics/job-intention',
    method: 'get'
  })
}

/**
 * 筛选模板管理API
 */

// 保存筛选模板
export function saveFilterTemplate(data) {
  return request({
    url: '/admin/filter-templates',
    method: 'post',
    data
  })
}

// 更新筛选模板
export function updateFilterTemplate(id, data) {
  return request({
    url: `/admin/filter-templates/${id}`,
    method: 'put',
    data
  })
}

// 删除筛选模板
export function deleteFilterTemplate(id) {
  return request({
    url: `/admin/filter-templates/${id}`,
    method: 'delete'
  })
}

// 获取用户的筛选模板列表
export function getUserFilterTemplates(dataSource = null) {
  return request({
    url: '/admin/filter-templates',
    method: 'get',
    params: dataSource ? { dataSource } : {}
  })
}

// 获取模板详情
export function getFilterTemplateById(id) {
  return request({
    url: `/admin/filter-templates/${id}`,
    method: 'get'
  })
}

// 设置默认模板
export function setDefaultFilterTemplate(id, dataSource) {
  return request({
    url: `/admin/filter-templates/${id}/set-default`,
    method: 'post',
    params: { dataSource }
  })
}

// 应用模板（增加使用次数）
export function applyFilterTemplate(id) {
  return request({
    url: `/admin/filter-templates/${id}/apply`,
    method: 'post'
  })
}

/**
 * 岗位批量推送API
 */

// 批量推送岗位
export function batchPushJobs(data) {
  return request({
    url: '/admin/job-push/batch',
    method: 'post',
    data
  })
}

// 获取用户的岗位推送记录
export function getUserPushRecords(params) {
  return request({
    url: '/admin/job-push/records',
    method: 'get',
    params
  })
}

// 更新推送记录状态
export function updatePushRecordStatus(id, status) {
  return request({
    url: `/admin/job-push/records/${id}/status`,
    method: 'put',
    params: { status }
  })
}

// 标记为已查看
export function markPushRecordAsViewed(id) {
  return request({
    url: `/admin/job-push/records/${id}/view`,
    method: 'post'
  })
}

// 统计未读推送数量
export function getUnreadPushCount() {
  return request({
    url: '/admin/job-push/unread-count',
    method: 'get'
  })
}

