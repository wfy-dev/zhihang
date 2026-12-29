import request from '@/utils/request'

/**
 * 企业资质审核一键联动变更（通过/驳回）
 * 核心业务接口，处理管理员点击"通过"或"驳回"后的全链路状态机流转
 * 
 * 【若通过（Approved）】
 * - 执行 UPDATE companies SET auth_status = 'approved' WHERE company_id = ?
 * - 一键联动激活：根据 company_id 找到该企业名下的所有 HR 账号，批量执行 UPDATE users SET status = 'active'
 * - 让该企业下属的 HR 瞬间获得登录系统发布岗位的权限
 * 
 * 【若驳回（Rejected）】
 * - 执行 UPDATE companies SET auth_status = 'rejected' WHERE company_id = ?
 * - 一键锁定/保持锁定：更新下属 HR 账号 users.status = 'frozen'（或保持 pending 锁定）
 * - 流水留痕：向 audit_records 表插入一条新记录
 * 
 * 高危操作：需要 'sys:company:audit_action' 权限
 * @param {Object} data - 审核参数
 * @param {number} data.companyId - 企业ID
 * @param {string} data.action - 审核动作（approved/rejected）
 * @param {string} data.reason - 拒绝原因（驳回时必填）
 * @returns {Promise} 操作结果
 */
export function auditCompany(data) {
  return request({
    url: '/admin/company/audit',
    method: 'post',
    data
  })
}

/**
 * 批量企业资质审核
 * 支持一次性审核多个企业申请，提高效率
 * 需要 'sys:company:audit_action' 权限
 * @param {Object} data - 批量审核参数
 * @param {Array<number>} data.companyIds - 企业ID数组
 * @param {string} data.auditResult - 审核结果（approved/rejected）
 * @param {string} data.rejectReason - 驳回原因（驳回时可选）
 * @returns {Promise} 操作结果
 */
export function batchAuditCompany(data) {
  return request({
    url: '/admin/company/batch-audit',
    method: 'post',
    data
  })
}

/**
 * 分页查询企业列表（待认证/已认证企业多条件检索）
 * @param {Object} data - 查询参数
 * @param {number} data.pageNum - 页码
 * @param {number} data.pageSize - 每页条数
 * @param {string} data.companyName - 企业名称（模糊搜索）
 * @param {string} data.creditCode - 统一社会信用代码（精确搜索）
 * @param {string} data.industry - 行业分类
 * @param {string} data.authStatus - 认证状态（pending/approved/rejected）
 * @returns {Promise} 返回分页数据
 */
export function getCompanyList(data) {
  return request({
    url: '/admin/company/list',
    method: 'post',
    data
  })
}

/**
 * 分页查询企业审核列表
 * @param {Object} data - 查询参数
 * @returns {Promise} 返回分页数据
 */
export function getCompanyAuditPage(data) {
  return request({
    url: '/admin/company/audit/list',
    method: 'post',
    data
  })
}

/**
 * 获取企业资质详情
 * @param {number} companyId - 企业ID
 * @returns {Promise} 返回企业详情数据
 */
export function getCompanyDetail(companyId) {
  return request({
    url: `/admin/company/detail/${companyId}`,
    method: 'get'
  })
}

/**
 * 审核通过企业
 * @param {Object} data - 审核参数
 * @param {number} data.companyId - 企业ID
 * @param {string} data.auditRemark - 审核备注（可选）
 * @returns {Promise} 操作结果
 */
export function approveCompany(data) {
  return request({
    url: '/admin/company/audit/approve',
    method: 'post',
    data
  })
}

/**
 * 审核驳回企业
 * @param {Object} data - 驳回参数
 * @param {number} data.companyId - 企业ID
 * @param {string} data.rejectReason - 驳回原因（必填）
 * @returns {Promise} 操作结果
 */
export function rejectCompany(data) {
  return request({
    url: '/admin/company/audit/reject',
    method: 'post',
    data
  })
}

/**
 * 获取企业审核历史
 * @param {number} companyId - 企业ID
 * @returns {Promise} 返回审核历史数组
 */
export function getCompanyAuditHistory(companyId) {
  return request({
    url: `/admin/company/audit/history/${companyId}`,
    method: 'get'
  })
}

/**
 * 企业资质拉黑下线
 * 将已通过的企业强制变更为rejected，联动封禁下属所有HR账号，下架所有岗位
 * 高危操作：需要 'sys:company:blacklist' 权限
 * @param {number} companyId - 企业ID
 * @param {string} reason - 拉黑/下架原因
 * @returns {Promise} 操作结果
 */
export function blacklistCompany(companyId, reason) {
  return request({
    url: `/admin/company/blacklist/${companyId}`,
    method: 'post',
    params: { reason }
  })
}

/**
 * 企业信用评级大盘多条件分页排行
 * 支撑前端信用看板主表格的异步渲染，默认按信用分从低到高或被诉次数从多到少倒序排列
 * @param {Object} params - 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.companyName - 企业名称（模糊搜索）
 * @param {string} params.creditCode - 统一社会信用代码（精确搜索）
 * @param {number} params.minCreditScore - 最低信用分
 * @param {number} params.maxCreditScore - 最高信用分
 * @param {string} params.sortBy - 排序字段（credit_score/resolved_complaint_count）
 * @param {string} params.sortOrder - 排序方式（asc/desc）
 * @returns {Promise} 返回分页数据
 */
export function getCompanyCreditRanking(params) {
  return request({
    url: '/admin/company-credit/ranking',
    method: 'get',
    params
  })
}

/**
 * 企业信用扣分历史与违规明细流
 * 为前端抽屉提供时光轴的历史数据，包含客诉裁决记录和管理员手动调分记录
 * @param {number} companyId - 企业ID
 * @returns {Promise} 返回历史记录数组
 */
export function getCompanyCreditHistory(companyId) {
  return request({
    url: `/admin/company-credit/history/${companyId}`,
    method: 'get'
  })
}

/**
 * 企业信用评级人工高精干预
 * 核心风控修改接口，处理管理员的手动加分/减分高危操作
 * 需要 'sys:company:adjust_credit' 权限
 * @param {Object} data - 调整参数
 * @param {number} data.companyId - 企业ID
 * @param {number} data.adjustScore - 调整分值（正数表示加分，负数表示减分）
 * @param {string} data.reason - 调整原因
 * @returns {Promise} 操作结果
 */
export function adjustCompanyCredit(data) {
  return request({
    url: '/admin/company-credit/adjust',
    method: 'post',
    data
  })
}
