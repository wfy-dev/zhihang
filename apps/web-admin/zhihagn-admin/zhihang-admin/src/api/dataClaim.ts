import request from '@/utils/request'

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

export interface ReviewRequest {
  approved: boolean
  remark: string
}

/**
 * 获取待审核列表
 */
export function getPendingClaims() {
  return request<DataClaimListResponse>({
    url: '/admin/data-claim/pending-claims',
    method: 'get'
  })
}

/**
 * 审核认领申请
 */
export function reviewClaim(claimId: number, data: ReviewRequest) {
  return request({
    url: `/admin/data-claim/claims/${claimId}/review`,
    method: 'post',
    data
  })
}

/**
 * 获取已通过列表
 */
export function getApprovedClaims() {
  return request<DataClaimListResponse>({
    url: '/admin/data-claim/approved-claims',
    method: 'get'
  })
}

/**
 * 获取已拒绝列表
 */
export function getRejectedClaims() {
  return request<DataClaimListResponse>({
    url: '/admin/data-claim/rejected-claims',
    method: 'get'
  })
}
