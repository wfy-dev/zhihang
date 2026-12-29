import { apiRequest } from './http'

export interface EmploymentAgentIntent {
  raw_message: string
  role_keywords: string[]
  city: string | null
  salary_min: number | null
  salary_max: number | null
  commute_preference: boolean
  parsed_skills: string[]
}

export interface EmploymentSkillProfile {
  source: string
  desired_job_title: string | null
  desired_city: string | null
  education: string | null
  skills: string[]
  salary_expectation_min: number | null
  salary_expectation_max: number | null
  public_tags: string[]
  service_notes: string[]
}

export interface EmploymentPolicyRecommendation {
  policy_id: number | null
  title: string
  target_group: string | null
  matched_reasons: string[]
  benefits: string | null
  apply_channel: string | null
  source_name: string | null
  source_url: string | null
  priority: number
}

export interface EmploymentJobRecommendation {
  job_id: number
  title: string
  company_name: string | null
  category: string | null
  city: string | null
  salary_min: number | null
  salary_max: number | null
  match_score: number
  match_reasons: string[]
  gap_notes: string[]
  required_skills: string[]
}

export interface CareerActionItem {
  title: string
  description: string
  priority: 'high' | 'medium' | 'low'
  related_skills: string[]
}

export interface ResumeDiagnosisReport {
  score: number
  strengths: string[]
  weaknesses: string[]
  suggestions: string[]
}

export interface JobseekerAgentResponse {
  reply: string
  intent?: EmploymentAgentIntent
  skill_profile?: EmploymentSkillProfile
  recommended_jobs?: EmploymentJobRecommendation[]
  policies?: EmploymentPolicyRecommendation[]
  career_actions?: CareerActionItem[]
  data_sources?: string[]
  resume_diagnosis?: ResumeDiagnosisReport
  suggested_interview_job?: string
}

export const chatWithJobseekerAgent = async (payload: {
  message: string
  history?: Array<{ role: 'user' | 'assistant', content: string }>
  desired_job_title?: string
  desired_city?: string
  skills?: string[]
  education?: string
  salary_expectation_min?: number
  salary_expectation_max?: number
  top_n?: number
}): Promise<JobseekerAgentResponse> =>
  apiRequest<JobseekerAgentResponse>('/employment-agent/jobseeker/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
