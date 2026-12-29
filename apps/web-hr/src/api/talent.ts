import { apiRequest } from '../services/http'

export interface TalentSearchParams {
  keyword?: string
  name?: string
  education?: string
  skill?: string
  employment_status?: 'employed' | 'unemployed' | 'all'
  data_source?: 'record1' | 'record2' | 'both'
  page?: number
  page_size?: number
}

export interface TalentItem {
  id: number
  data_source: string
  name: string
  id_card_masked: string | null
  phone: string | null
  education: string | null
  skills: string | null
  company: string | null
  employment_status: string | null
  age: number | null
  gender: string | null
  location: string | null
}

export interface TalentSearchResponse {
  talents: TalentItem[]
  total: number
  page: number
  page_size: number
}

export interface TalentDetail {
  id: number
  data_source: string
  name: string
  id_card_masked: string | null
  phone: string | null
  email: string | null
  gender: string | null
  age: number | null
  location: string | null
  education: string | null
  major: string | null
  skills: string | null
  work_experience: string | null
  company: string | null
  position: string | null
  salary: string | null
  employment_status: string | null
  labour_force_flag: string | null
  created_at: string | null
  updated_at: string | null
}

export interface TalentStatistics {
  total_count: number
  employed_count: number
  unemployed_count: number
  education_distribution: Record<string, number>
  top_skills: Array<{ skill: string; count: number }>
}

export function searchTalent(params: TalentSearchParams) {
  return apiRequest<TalentSearchResponse>('/hr/talent/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params)
  })
}

export function getTalentDetail(recordId: number, dataSource: string = 'record1') {
  const url = `/hr/talent/${recordId}?data_source=${dataSource}`
  return apiRequest<TalentDetail>(url, { method: 'GET' })
}

export function getTalentStatistics() {
  return apiRequest<TalentStatistics>('/hr/talent/statistics', { method: 'GET' })
}
