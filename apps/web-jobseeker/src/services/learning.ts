import { apiRequest } from './http'

export interface LearningUser {
  id: number
  username: string
  email?: string | null
  target_position?: string | null
}

export interface LearningJob {
  id: number
  title: string
  company?: string | null
  category?: string | null
  description?: string | null
  requirements?: string | null
  city?: string | null
}

export interface DimensionGap {
  dimension: string
  dimension_name: string
  current: number
  expected: number
  gap: number
  severity?: string
}

export interface MissingSkill {
  id: number
  name: string
  importance: number
  severity?: string
}

export interface RecommendedResource {
  resource_id: number
  title: string
  type: string
  url?: string | null
  target_ability: string
  target_ability_name: string
  estimated_hours: number
  difficulty: string
  priority_score: number
  reason: string
  fit_level?: string
  score_detail?: Record<string, number>
  learning_objective?: string
  knowledge_tags?: string[]
  matched_skills: string[]
}

export interface WeeklyTask {
  resource_id?: number
  title: string
  task_content: string
  estimated_hours: number
  target_ability?: string
  target_ability_name?: string
}

export interface WeeklyPlan {
  week: number
  theme: string
  focus_dimension?: string
  focus_dimension_name?: string
  tasks: WeeklyTask[]
  milestone: string
  review_task?: string
  estimated_hours: number
}

export interface KnowledgeResource {
  id: number
  source_table?: string
  source_id?: number
  title: string
  type: string
  resource_category?: string
  url?: string | null
  knowledge_tags?: string[]
  target_ability: string
  estimated_hours: number
  difficulty: string
  skills: Array<{
    id: number
    name: string
    category?: string | null
    weight?: number
  }>
  summary?: string
  popularity?: number
}

export interface LearningRecommendation {
  user_id: number
  target_job_id: number
  gap_analysis: {
    top_gap_dimension: string
    top_gap_dimension_name: string
    missing_skills: MissingSkill[]
    missing_skill_count?: number
    readiness_score?: number
    dimension_gaps: DimensionGap[]
  }
  recommended_resources: RecommendedResource[]
  weekly_plan: WeeklyPlan[]
  expected_improvement: string
  estimated_total_hours: number
  knowledge_base_summary?: {
    resource_count: number
    resource_type_distribution: Record<string, number>
    ability_distribution?: Record<string, number>
    missing_skill_coverage?: Record<string, number>
    covered_missing_skill_count?: number
  }
  recommendation_meta?: {
    strategy: string
    score_weights: Record<string, number>
    confidence_score: number
  }
  plan_id?: number
}

export interface RecommendationPayload {
  user_id: number
  target_job_id: number
  available_hours_per_week: number
  target_weeks: number
  persist: boolean
}

export const fetchLearningUsers = (): Promise<LearningUser[]> =>
  apiRequest<LearningUser[]>('/learning-recommendations/users')

export const fetchLearningJobs = (): Promise<LearningJob[]> =>
  apiRequest<LearningJob[]>('/learning-recommendations/jobs')

export const fetchKnowledgeBase = (params?: {
  skill?: string
  resource_type?: string
  difficulty?: string
}): Promise<KnowledgeResource[]> => {
  const query = new URLSearchParams()
  if (params?.skill) query.set('skill', params.skill)
  if (params?.resource_type) query.set('resource_type', params.resource_type)
  if (params?.difficulty) query.set('difficulty', params.difficulty)
  const suffix = query.toString() ? `?${query.toString()}` : ''
  return apiRequest<KnowledgeResource[]>(`/learning-recommendations/knowledge-base${suffix}`)
}

export const fetchResourceLibrary = (params?: {
  skill?: string
  resource_type?: string
  difficulty?: string
}): Promise<KnowledgeResource[]> => {
  const query = new URLSearchParams()
  if (params?.skill) query.set('skill', params.skill)
  if (params?.resource_type) query.set('resource_type', params.resource_type)
  if (params?.difficulty) query.set('difficulty', params.difficulty)
  const suffix = query.toString() ? `?${query.toString()}` : ''
  return apiRequest<KnowledgeResource[]>(`/learning-recommendations/resource-library${suffix}`)
}

export const createLearningRecommendation = (
  payload: RecommendationPayload,
): Promise<LearningRecommendation> =>
  apiRequest<LearningRecommendation>('/learning-recommendations', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

const postRecommendationPart = <T>(path: string, payload: RecommendationPayload): Promise<T> =>
  apiRequest<T>(path, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const fetchGapAnalysis = (
  payload: RecommendationPayload,
): Promise<Pick<LearningRecommendation, 'user_id' | 'target_job_id' | 'gap_analysis'>> =>
  postRecommendationPart('/learning-recommendations/gap-analysis', payload)

export const fetchRecommendedResources = (
  payload: RecommendationPayload,
  limit = 12,
): Promise<Pick<LearningRecommendation, 'user_id' | 'target_job_id' | 'recommended_resources' | 'knowledge_base_summary' | 'recommendation_meta'>> =>
  postRecommendationPart(`/learning-recommendations/recommended-resources?limit=${limit}`, payload)

export const fetchLearningPath = (
  payload: RecommendationPayload,
): Promise<Pick<LearningRecommendation, 'user_id' | 'target_job_id' | 'weekly_plan'>> =>
  postRecommendationPart('/learning-recommendations/learning-path', payload)

export const fetchExpectedImprovement = (
  payload: RecommendationPayload,
): Promise<{
  user_id: number
  target_job_id: number
  expected_improvement: string
  readiness_score?: number
  top_gap_dimension?: string
  top_gap_dimension_name?: string
}> => postRecommendationPart('/learning-recommendations/expected-improvement', payload)

export const fetchTimeEstimate = (
  payload: RecommendationPayload,
): Promise<{
  user_id: number
  target_job_id: number
  estimated_total_hours: number
  target_weeks: number
  available_hours_per_week: number
  weekly_hours: Array<{ week: number; estimated_hours: number; task_count: number }>
}> => postRecommendationPart('/learning-recommendations/time-estimate', payload)
