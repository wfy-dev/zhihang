import request from '@/utils/request';

/**
 * 岗位监管大盘多条件分页检索
 * 支撑前端监管主表格的数据加载、分页与复杂多条件筛选
 * @param {object} params 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.jobTitle - 岗位名称（模糊搜索）
 * @param {string} params.companyName - 企业名称（模糊搜索）
 * @param {string} params.status - 岗位状态（active/banned/pending）
 * @param {number} params.salaryMin - 最低薪资
 * @param {number} params.salaryMax - 最高薪资
 * @param {string} params.city - 工作城市
 * @param {string} params.sortBy - 排序字段（complaint_count/publish_time）
 * @param {string} params.sortOrder - 排序方式（asc/desc）
 */
export function getJobRegulateList(params) {
  return request({
    url: '/admin/job-regulate/list',
    method: 'post',
    data: params
  });
}

/**
 * 岗位违规下架与一键信令联动通知
 * 核心风控高危接口，处理强制下架动作
 * 【断路拦截一】变更岗位状态为banned
 * 【断路拦截二】一键信令级联动通知HR
 * 【断路拦截三】惩罚性企业信用扣分（-15分）
 * 【审计留痕】写入operation_logs表
 * @param {object} data 请求体
 * @param {number} data.jobId - 岗位ID
 * @param {string} data.violationType - 违规类型（虚假招聘/涉嫌套路贷/薪资欺诈/刷屏灌水）
 * @param {string} data.banReason - 下架原因
 */
export function banJob(data) {
  return request({
    url: '/admin/job-regulate/ban',
    method: 'post',
    data: data
  });
}

/**
 * 审核通过岗位发布申请
 * 变更岗位状态从pending到active，岗位正式上线展示
 * @param {number} jobId - 岗位ID
 */
export function approveJob(jobId) {
  return request({
    url: `/admin/job-regulate/audit/${jobId}/approve`,
    method: 'post'
  });
}

/**
 * 审核驳回岗位发布申请
 * 变更岗位状态从pending到rejected，并记录驳回原因
 * @param {object} data 请求体
 * @param {number} data.jobId - 岗位ID
 * @param {string} data.rejectReason - 驳回/要求修改原因
 */
export function rejectJob(data) {
  return request({
    url: `/admin/job-regulate/audit/${data.jobId}/reject`,
    method: 'post',
    data: { reason: data.rejectReason }
  });
}

/**
 * 下架处罚历史流水查看
 * 为前端弹窗提供历史下架记录明细
 * @param {number} jobId - 岗位ID
 */
export function getJobBanHistory(jobId) {
  return request({
    url: `/admin/job-regulate/ban-history/${jobId}`,
    method: 'get'
  });
}
