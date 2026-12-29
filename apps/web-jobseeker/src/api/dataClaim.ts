import { apiRequest } from '../services/http'

export interface ExternalRecordMatchItem {
  id: number
  name: string
  idcard_number: string | null
  phone: string | null
  employment_company_name: string | null
  education_degree: string | null
  matched_field: string
}

export interface DataClaimFindResponse {
  records: ExternalRecordMatchItem[]
  total: number
}

export interface DataClaimSubmitRequest {
  data_source: 'record1' | 'record2'
  external_record_id: number
  id_card: string
  name: string
}

export interface DataClaimSubmitResponse {
  claim_id: number
  status: string
  message: string
}

export interface DataClaimRecord {
  id: number
  user_id: number
  data_source: string
  external_record_id: number
  id_card: string
  name: string
  status: string
  reviewed_by: number | null
  reviewed_at: string | null
  review_remark: string | null
  created_at: string
}

export interface DataClaimListResponse {
  claims: DataClaimRecord[]
  total: number
}

// 根据身份证号查找匹配的外部数据记录
export function findMatchingRecords(idCard: string, dataSource: 'record1' | 'record2' = 'record1') {
  return apiRequest<DataClaimFindResponse>('/data-claim/find-matching', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id_card: idCard, data_source: dataSource })
  })
}

// 提交数据认领申请
export function submitDataClaim(request: DataClaimSubmitRequest) {
  return apiRequest<DataClaimSubmitResponse>('/data-claim/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request)
  })
}

// 获取我的认领记录
export function getMyClaims() {
  return apiRequest<DataClaimListResponse>('/data-claim/my-claims', { method: 'GET' })
}

// 取消认领申请
export function cancelClaim(claimId: number) {
  return apiRequest<{ message: string }>(`/data-claim/claims/${claimId}`, { method: 'DELETE' })
}

// 激活已认领数据
export function activateClaim(claimId: number) {
  return apiRequest<{ message: string }>(`/data-claim/claims/${claimId}/activate`, { method: 'POST' })
}
