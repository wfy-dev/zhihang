import { apiRequest } from '../services/http'

export interface StandardizedJobDraft {
  title: string
  category: string | null
  description: string | null
  requirements: string | null
  salary_type: string
  salary_min: number | null
  salary_max: number | null
  city: string | null
  experience_required: string | null
  education_required: string | null
  status: string
}

export interface HrJobDraftResponse {
  reply: string
  draft: StandardizedJobDraft
  extracted_keywords: string[]
  missing_fields: string[]
  confidence: number
}

export interface CompanyProfileSummary {
  company_id: number | null
  company_name: string | null
  active_jobs: number
  dominant_categories: string[]
  hiring_cities: string[]
  skill_demand: string[]
  recent_application_count: number
  profile_summary: string
}

export interface HrCandidateRecommendation {
  record_id: number
  data_source: string
  name: string
  id_card_masked: string | null
  education: string | null
  skills: string | null
  company: string | null
  employment_status: string | null
  match_score: number
  match_reasons: string[]
  risk_notes: string[]
  policy_tags: string[]
}

export interface HrCandidateRecommendResponse {
  reply: string
  job_context: StandardizedJobDraft
  company_profile: CompanyProfileSummary
  candidates: HrCandidateRecommendation[]
  monitoring_summary: string
  data_sources: string[]
}
export interface CompanyDiagnosisReport {
  score: number
  strengths: string[]
  weaknesses: string[]
  suggestions: string[]
}

export interface HrAgentChatResponse {
  reply: string
  draft?: StandardizedJobDraft
  candidates?: HrCandidateRecommendation[]
  company_diagnosis?: CompanyDiagnosisReport
}

export const draftHrJob = async (message: string): Promise<HrJobDraftResponse> =>
  apiRequest<HrJobDraftResponse>('/employment-agent/hr/job-draft', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  })

export const recommendCandidates = async (payload: {
  message?: string
  job_id?: number
  job_draft?: StandardizedJobDraft
  top_n?: number
}): Promise<HrCandidateRecommendResponse> =>
  apiRequest<HrCandidateRecommendResponse>('/employment-agent/hr/candidate-recommendations', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const getCompanyProfile = async (): Promise<CompanyProfileSummary> =>
  apiRequest<CompanyProfileSummary>('/employment-agent/hr/company-profile')

export const chatWithHrAgent = async (payload: {
  message: string
  history?: { role: string; content: string }[]
}): Promise<HrAgentChatResponse> =>
  apiRequest<HrAgentChatResponse>('/employment-agent/hr/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
