import request from '@/utils/request';

/**
 * 客诉工单分页大盘接口
 * 为前端提供多条件筛选的客诉列表
 * @param {object} params 查询参数
 * @param {number} params.pageNum - 页码
 * @param {number} params.pageSize - 每页条数
 * @param {string} params.status - 工单状态（pending/processing/resolved/rejected）
 * @param {string} params.targetType - 投诉对象类型（company/job/seeker）
 * @param {string} params.startTime - 开始时间（YYYY-MM-DD HH:mm:ss）
 * @param {string} params.endTime - 结束时间（YYYY-MM-DD HH:mm:ss）
 */
export function getComplaintList(params) {
  console.log('🔍 请求客诉列表，参数:', params);
  return request({
    url: '/admin/complaint/list',
    method: 'post',
    data: params
  }).then(res => {
    console.log('✅ 客诉列表响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 客诉列表请求失败:', err);
    throw err;
  });
}

/**
 * 客诉证据链与对象详情获取接口
 * 前端点击【审阅】拉出抽屉时调用，获取全量证据与涉事企业/岗位现状
 * @param {number} complaintId - 客诉ID
 */
export function getComplaintDetail(complaintId) {
  console.log('🔍 请求客诉详情，ID:', complaintId);
  return request({
    url: `/admin/complaint/detail/${complaintId}`,
    method: 'get'
  }).then(res => {
    console.log('✅ 客诉详情响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 客诉详情请求失败:', err);
    throw err;
  });
}

/**
 * 一键下发仲裁与多维惩戒接口（核心高危）
 * 处理前端提交的仲裁书与惩戒措施
 * 【步骤1】更新complaints表状态为resolved，写入verdict和processed_by
 * 【步骤2】风控断路器-如果勾选下架则UPDATE jobs SET status='rejected'
 * 【步骤3】风控惩戒-扣除企业信用分
 * 【步骤4】审计留痕-写入operation_logs(JSONB格式)
 * 【步骤5】双向信令通知-向user_notifications插入两条站内信（求职者和HR）
 * @param {object} data 请求体
 * @param {number} data.complaintId - 客诉ID
 * @param {string} data.verdict - 裁决结论文本
 * @param {boolean} data.shouldBanJob - 是否强制下架关联岗位
 * @param {number} data.deductScore - 扣减企业信用分数值
 */
export function submitArbitration(data) {
  console.log('🔍 提交仲裁，参数:', data);
  return request({
    url: '/admin/complaint/arbitrate',
    method: 'post',
    data: data
  }).then(res => {
    console.log('✅ 仲裁提交响应:', res);
    return res;
  }).catch(err => {
    console.error('❌ 仲裁提交失败:', err);
    throw err;
  });
}
