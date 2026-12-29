import { apiRequest } from './http'

export interface EducationItem {
  school: string
  degree: string
  major: string
  start_date: string
  end_date: string
  courses?: string[]  // 相关课程列表（可选）
}

export interface ProjectItem {
  name: string
  role: string
  highlights: string
}

export interface ResumeProfile {
  name: string
  phone: string
  email: string
  city: string
  target_role: string
  target_salary: string
  skills: string[]
  educations: EducationItem[]
  projects: ProjectItem[]
  raw_text: string
  source_file_name: string
  updated_at: string
}

export interface ResumeItem {
  resume_id: number
  version: number
  file_name: string | null
  file_url: string | null
  is_default: boolean
  updated_at: string
  created_at: string
}

export interface ResumeListResponse {
  items: ResumeItem[]
  page: number
  page_size: number
  total: number
}

export interface ResumeDetailResponse {
  resume: ResumeItem
  profile: ResumeProfile | null
}


export const createEmptyProfile = (): ResumeProfile => ({
  name: '',
  phone: '',
  email: '',
  city: '',
  target_role: '',
  target_salary: '',
  skills: [],
  educations: [],
  projects: [],
  raw_text: '',
  source_file_name: '',
  updated_at: '',
})

export const parseResumeFile = async (file: File): Promise<ResumeProfile> => {
  const formData = new FormData()
  formData.append('file', file)
  return apiRequest<ResumeProfile>('/resume/parse', {
    method: 'POST',
    body: formData,
  })
}

export const saveResumeProfile = async (profile: ResumeProfile): Promise<void> => {
  await apiRequest<{ message: string }>('/resume/profile', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(profile),
  })
}

export const getLatestProfile = async (): Promise<ResumeProfile | null> =>
  apiRequest<ResumeProfile | null>('/resume/profile/latest')

export const listResumes = async (params: { page?: number; page_size?: number } = {}): Promise<ResumeListResponse> => {
  const search = new URLSearchParams()
  if (params.page) {
    search.set('page', String(params.page))
  }
  if (params.page_size) {
    search.set('page_size', String(params.page_size))
  }
  const query = search.toString()
  return apiRequest<ResumeListResponse>(`/resume/list${query ? `?${query}` : ''}`)
}

export const getResumeDetail = async (resumeId: number): Promise<ResumeDetailResponse> =>
  apiRequest<ResumeDetailResponse>(`/resume/${resumeId}`)

export const setDefaultResume = async (resumeId: number): Promise<void> => {
  await apiRequest<{ message: string }>(`/resume/${resumeId}/default`, {
    method: 'PATCH',
  })
}
