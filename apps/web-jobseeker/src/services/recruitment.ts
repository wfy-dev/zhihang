import { apiRequest } from './http'
import { getSession } from './auth'

const DEFAULT_API_BASE = '/api'
const API_BASE = (import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE).replace(/\/+$/, '')

export interface JobItem {
  job_id: number
  company_id: number
  company_name: string | null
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
  publish_time: string | null
  close_time: string | null
  created_by: number | null
  created_at: string
  updated_at: string
  is_favorited: boolean
}

export interface JobListResponse {
  items: JobItem[]
  page: number
  page_size: number
  total: number
}

export interface ApplicationItem {
  application_id: number
  job_id: number
  job_title: string
  company_name: string | null
  resume_id: number
  status: string
  match_score: number | null
  cover_letter: string | null
  applied_time: string
  last_update: string
}

export interface ApplicationListResponse {
  items: ApplicationItem[]
  page: number
  page_size: number
  total: number
}

export interface ApplicationStatusLogItem {
  log_id: number
  from_status: string | null
  to_status: string
  operator_id: number | null
  operator_type: string | null
  remark: string | null
  created_at: string
}

export interface ApplicationDetailResponse {
  application: ApplicationItem
  logs: ApplicationStatusLogItem[]
}

export interface DashboardMetricItem {
  key: string
  label: string
  value: string
}

export interface AnnouncementItem {
  announcement_id: number
  title: string
  content: string
  publish_time: string | null
}

export interface JobseekerDashboardResponse {
  metrics: DashboardMetricItem[]
  recommended_jobs: JobItem[]
  recent_applications: ApplicationItem[]
  announcements: AnnouncementItem[]
  unread_notifications: number
  pending_todos: number
}

export interface NotificationItem {
  notification_id: number
  biz_type: string | null
  biz_id: number | null
  title: string
  content: string
  is_read: boolean
  read_at: string | null
  created_at: string
}

export interface NotificationListResponse {
  items: NotificationItem[]
  page: number
  page_size: number
  total: number
}

export interface TodoItem {
  todo_id: number
  title: string
  description: string | null
  status: string
  priority: string | null
  action_url: string | null
  due_at: string | null
  created_at: string
  updated_at: string
}

export interface TodoListResponse {
  items: TodoItem[]
  page: number
  page_size: number
  total: number
}
export interface InterviewQuestionRecord {
  question_id: string
  phase: string
  question: string
  answer: string
  score: number
  feedback: string
  asked_at: string
  answered_at: string
}

export interface InterviewSessionRecord {
  session_id: string
  user_id: string
  target_job_title: string
  interview_mode: 'text' | 'voice'
  difficulty: 'easy' | 'medium' | 'hard'
  started_at: string
  ended_at: string
  question_records: InterviewQuestionRecord[]
  overall_score: number
  dimension_scores: Record<string, number>
}

export interface DiagnosisGapDetail {
  dimension: string
  current_score: number
  expected_score: number
  gap_score: number
}

export interface DiagnosisSuggestion {
  dimension: string
  title: string
  action_items: string[]
}

export interface DiagnosisReport {
  report_id: string
  session_id: string
  user_id: string
  generated_at: string
  overall_score: number
  dimension_scores: Record<string, number>
  top_gap_dimensions: string[]
  gap_details?: DiagnosisGapDetail[]
  improvement_suggestions: DiagnosisSuggestion[]
  updated_profile?: Record<string, unknown>
}

export interface LearningTask {
  task_id: string
  title: string
  resource_type: string
  resource_id?: string
  estimated_hours: number
  notes?: string
}

export interface LearningWeekPlan {
  week: number
  theme: string
  milestone: string
  tasks: LearningTask[]
}

export interface LearningPath {
  plan_id: string
  user_id: string
  target_job_title: string
  generated_at: string
  total_weeks: number
  estimated_total_hours: number
  expected_match_improvement?: string
  weeks: LearningWeekPlan[]
}

export interface InterviewWorkflowObservability {
  request_id: string
  node_timings_ms: Record<string, number>
  failed_node?: string | null
  retry_logs: Array<{
    node: string
    attempt: number
    status: string
    duration_ms: number
    error?: string | null
    timestamp: string
  }>
}

export interface InterviewWorkflowResponse {
  request_id: string
  status: 'ok' | 'partial' | 'failed'
  user_id: string
  target_job_title: string
  started_at: string
  interview_session: InterviewSessionRecord | null
  diagnosis_report: DiagnosisReport | null
  learning_path: LearningPath | null
  errors: string[]
  observability?: InterviewWorkflowObservability | null
}

export interface InterviewWorkflowHistoryItem extends InterviewWorkflowResponse {
  invoked_at?: string | null
}

export interface InterviewWorkflowHistoryListResponse {
  items: InterviewWorkflowHistoryItem[]
  page: number
  page_size: number
  total: number
}

export type InterviewChatActionType = 'hint' | 'skip' | 'redo' | 'pause' | 'resume' | 'finish'

export interface InterviewChatMessageItem {
  role: 'interviewer' | 'candidate' | 'system'
  content: string
  timestamp: string
  phase?: string | null
  question_order?: number | null
}

export interface InterviewChatRealtimeFeedback {
  score?: number | null
  feedback?: string | null
  dimension_hint?: string | null
}

export interface InterviewChatSessionSnapshot {
  session_id: number
  request_id: string
  user_id: string
  target_job_title: string
  status: string
  interview_mode: 'text' | 'voice' | string
  current_stage: string
  started_at?: string | null
  ended_at?: string | null
  total_answered: number
  total_questions: number
  can_finalize: boolean
  pending_question_order?: number | null
  messages: InterviewChatMessageItem[]
  latest_feedback?: InterviewChatRealtimeFeedback | null
}

export interface InterviewChatMessageResponse {
  session: InterviewChatSessionSnapshot
  next_question?: string | null
}

export interface InterviewChatActionResponse {
  session: InterviewChatSessionSnapshot
  action_message: string
  next_question?: string | null
}

export interface InterviewChatReportResponse extends InterviewWorkflowResponse {
  session_id: number
}

export interface InterviewChatSessionStreamSnapshotEvent {
  session: InterviewChatSessionSnapshot
  server_time?: string
}

export interface InterviewChatSessionStreamDoneEvent {
  reason?: string
  session_id?: number
}

export interface InterviewChatSessionEventStreamOptions {
  poll_interval?: number
  max_events?: number
  last_event_id?: string
  signal?: AbortSignal
  onSnapshot?: (payload: InterviewChatSessionStreamSnapshotEvent, context: { eventId?: string }) => void
  onDone?: (payload: InterviewChatSessionStreamDoneEvent, context: { eventId?: string }) => void
  onError?: (message: string, context: { eventId?: string }) => void
}

export interface InterviewChatStreamSubscription {
  close: () => void
  closed: Promise<void>
}

interface ActionMessageResponse {
  message: string
}

const buildQuery = (params: Record<string, string | number | boolean | undefined | null>): string => {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === '') {
      return
    }
    search.set(key, String(value))
  })
  const query = search.toString()
  return query ? `?${query}` : ''
}

export const getJobseekerDashboard = async (): Promise<JobseekerDashboardResponse> =>
  apiRequest<JobseekerDashboardResponse>('/dashboard/jobseeker')

export const listPublishedJobs = async (params: {
  page?: number
  page_size?: number
  keyword?: string
  city?: string
  category?: string
} = {}): Promise<JobListResponse> =>
  apiRequest<JobListResponse>(
    `/jobs${buildQuery({
      page: params.page,
      page_size: params.page_size,
      keyword: params.keyword,
      city: params.city,
      category: params.category,
    })}`,
  )

export const listFavoriteJobs = async (params: { page?: number; page_size?: number } = {}): Promise<JobListResponse> =>
  apiRequest<JobListResponse>(
    `/jobs/favorites${buildQuery({
      page: params.page,
      page_size: params.page_size,
    })}`,
  )

export const favoriteJob = async (jobId: number): Promise<ActionMessageResponse> =>
  apiRequest<ActionMessageResponse>(`/jobs/${jobId}/favorite`, {
    method: 'POST',
  })

export const unfavoriteJob = async (jobId: number): Promise<ActionMessageResponse> =>
  apiRequest<ActionMessageResponse>(`/jobs/${jobId}/favorite`, {
    method: 'DELETE',
  })

export const applyJob = async (
  jobId: number,
  payload: { resume_id?: number; cover_letter?: string } = {},
): Promise<ApplicationItem> =>
  apiRequest<ApplicationItem>(`/jobs/${jobId}/apply`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const createInterviewChatSession = async (payload: {
  target_job_title: string
  request_id?: string
  interview_mode?: 'text' | 'voice'
}): Promise<InterviewChatSessionSnapshot> =>
  apiRequest<InterviewChatSessionSnapshot>('/agents/interview-chat/sessions', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const sendInterviewChatMessage = async (
  sessionId: number,
  payload: { answer: string },
): Promise<InterviewChatMessageResponse> =>
  apiRequest<InterviewChatMessageResponse>(`/agents/interview-chat/sessions/${sessionId}/messages`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const operateInterviewChatSession = async (
  sessionId: number,
  payload: { action: InterviewChatActionType },
): Promise<InterviewChatActionResponse> =>
  apiRequest<InterviewChatActionResponse>(`/agents/interview-chat/sessions/${sessionId}/actions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const getInterviewChatSession = async (sessionId: number): Promise<InterviewChatSessionSnapshot> =>
  apiRequest<InterviewChatSessionSnapshot>(`/agents/interview-chat/sessions/${sessionId}`)
export const streamInterviewChatSessionEvents = async (
  sessionId: number,
  options: InterviewChatSessionEventStreamOptions = {},
): Promise<InterviewChatStreamSubscription> => {
  const token = getSession()?.access_token
  if (!token) {
    throw new Error('登录状态已失效，请重新登录。')
  }
  const query = buildQuery({
    poll_interval: options.poll_interval,
    max_events: options.max_events,
  })
  const abortController = new AbortController()
  const outerSignal = options.signal
  const onOuterAbort = () => abortController.abort()
  if (outerSignal) {
    if (outerSignal.aborted) {
      abortController.abort()
    } else {
      outerSignal.addEventListener('abort', onOuterAbort)
    }
  }

  let response: Response
  try {
    const headers = new Headers()
    headers.set('Authorization', `Bearer ${token}`)
    if (options.last_event_id) {
      headers.set('Last-Event-ID', options.last_event_id)
    }
    response = await fetch(`${API_BASE}/agents/interview-chat/sessions/${sessionId}/events${query}`, {
      method: 'GET',
      headers,
      signal: abortController.signal,
    })
  } catch (error) {
    if (abortController.signal.aborted) {
      throw new Error('事件流已取消。')
    }
    throw error instanceof Error ? error : new Error('连接事件流失败。')
  }

  if (!response.ok) {
    let detail = `事件流连接失败（${response.status}）`
    try {
      const payload = (await response.json()) as { detail?: string }
      if (payload?.detail) {
        detail = payload.detail
      }
    } catch {
      // ignore parse error
    }
    throw new Error(detail)
  }

  if (!response.body) {
    throw new Error('浏览器不支持流式读取，请升级后重试。')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let lastEventId: string | undefined = options.last_event_id
  let buffer = ''
  let currentEvent = 'message'
  let currentEventId: string | undefined
  let currentDataLines: string[] = []

  const resetCurrentEvent = () => {
    currentEvent = 'message'
    currentEventId = undefined
    currentDataLines = []
  }

  const dispatchCurrentEvent = () => {
    if (!currentDataLines.length && !currentEventId) {
      resetCurrentEvent()
      return
    }
    const rawData = currentDataLines.join('\n')
    let parsedData: unknown = null
    if (rawData) {
      try {
        parsedData = JSON.parse(rawData)
      } catch {
        parsedData = rawData
      }
    }
    const eventId = currentEventId || lastEventId
    if (currentEventId) {
      lastEventId = currentEventId
    }

    if (currentEvent === 'session_snapshot') {
      const payload = parsedData as InterviewChatSessionStreamSnapshotEvent | null
      if (payload?.session) {
        options.onSnapshot?.(payload, { eventId })
      }
    } else if (currentEvent === 'done') {
      options.onDone?.((parsedData || {}) as InterviewChatSessionStreamDoneEvent, { eventId })
    } else if (currentEvent === 'error') {
      const payload = parsedData as { detail?: string } | null
      options.onError?.(payload?.detail || '会话事件流出现错误。', { eventId })
    }
    resetCurrentEvent()
  }

  const processLine = (line: string) => {
    if (!line) {
      dispatchCurrentEvent()
      return
    }
    if (line.startsWith(':')) {
      return
    }
    const colonIndex = line.indexOf(':')
    const field = colonIndex < 0 ? line : line.slice(0, colonIndex)
    let value = colonIndex < 0 ? '' : line.slice(colonIndex + 1)
    if (value.startsWith(' ')) {
      value = value.slice(1)
    }

    if (field === 'event') {
      currentEvent = value || 'message'
    } else if (field === 'data') {
      currentDataLines.push(value)
    } else if (field === 'id') {
      currentEventId = value || undefined
    }
  }

  const closed = (async () => {
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) {
          break
        }
        buffer += decoder.decode(value, { stream: true })
        let lineBreakIndex = buffer.indexOf('\n')
        while (lineBreakIndex >= 0) {
          const rawLine = buffer.slice(0, lineBreakIndex)
          const line = rawLine.endsWith('\r') ? rawLine.slice(0, -1) : rawLine
          processLine(line)
          buffer = buffer.slice(lineBreakIndex + 1)
          lineBreakIndex = buffer.indexOf('\n')
        }
      }
      if (buffer.trim().length > 0) {
        processLine(buffer.trimEnd())
      }
      dispatchCurrentEvent()
    } catch (error) {
      if (!abortController.signal.aborted) {
        options.onError?.(error instanceof Error ? error.message : '会话事件流读取失败。', {
          eventId: lastEventId,
        })
      }
    } finally {
      if (outerSignal) {
        outerSignal.removeEventListener('abort', onOuterAbort)
      }
      reader.releaseLock()
    }
  })()

  return {
    close: () => abortController.abort(),
    closed,
  }
}

export const finalizeInterviewChatSession = async (sessionId: number): Promise<InterviewChatReportResponse> =>
  apiRequest<InterviewChatReportResponse>(`/agents/interview-chat/sessions/${sessionId}/finalize`, {
    method: 'POST',
  })

export const getInterviewChatReport = async (sessionId: number): Promise<InterviewChatReportResponse> =>
  apiRequest<InterviewChatReportResponse>(`/agents/interview-chat/sessions/${sessionId}/report`)

export const listInterviewWorkflowHistory = async (params: {
  page?: number
  page_size?: number
} = {}): Promise<InterviewWorkflowHistoryListResponse> =>
  apiRequest<InterviewWorkflowHistoryListResponse>(
    `/agents/interview-workflow/history${buildQuery({
      page: params.page,
      page_size: params.page_size,
    })}`,
  )

export const listMyApplications = async (params: {
  page?: number
  page_size?: number
  status?: string
} = {}): Promise<ApplicationListResponse> =>
  apiRequest<ApplicationListResponse>(
    `/applications/my${buildQuery({
      page: params.page,
      page_size: params.page_size,
      status: params.status,
    })}`,
  )

export const getApplicationDetail = async (applicationId: number): Promise<ApplicationDetailResponse> =>
  apiRequest<ApplicationDetailResponse>(`/applications/${applicationId}`)

export const listNotifications = async (params: {
  page?: number
  page_size?: number
  is_read?: boolean
} = {}): Promise<NotificationListResponse> =>
  apiRequest<NotificationListResponse>(
    `/notifications${buildQuery({
      page: params.page,
      page_size: params.page_size,
      is_read: params.is_read,
    })}`,
  )

export const markNotificationRead = async (notificationId: number): Promise<ActionMessageResponse> =>
  apiRequest<ActionMessageResponse>(`/notifications/${notificationId}/read`, {
    method: 'PATCH',
  })

export const markAllNotificationsRead = async (): Promise<ActionMessageResponse> =>
  apiRequest<ActionMessageResponse>('/notifications/read-all', {
    method: 'PATCH',
  })

export const listTodos = async (params: {
  page?: number
  page_size?: number
  status?: string
} = {}): Promise<TodoListResponse> =>
  apiRequest<TodoListResponse>(
    `/todos${buildQuery({
      page: params.page,
      page_size: params.page_size,
      status: params.status,
    })}`,
  )

export const createTodo = async (payload: {
  title: string
  description?: string
  priority?: string
  action_url?: string
  due_at?: string
}): Promise<TodoItem> =>
  apiRequest<TodoItem>('/todos', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const updateTodoStatus = async (todoId: number, status: string): Promise<TodoItem> =>
  apiRequest<TodoItem>(`/todos/${todoId}/status`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ status }),
  })

export const runInterviewWorkflow = async (payload: {
  target_job_title: string
  request_id?: string
}): Promise<InterviewWorkflowResponse> =>
  apiRequest<InterviewWorkflowResponse>('/agents/interview-workflow', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export interface JobMatchRequest {
  resume_id?: number
}

export interface JobMatchResponse {
  job_id: number
  job_title: string
  company_name: string | null
  match_score: number
  match_skills: string[]
  match_missing: string[]
  match_summary: string
  salary_match: boolean
  city_match: boolean
}

export interface JobSimilarItem {
  job_id: number
  title: string
  company_name: string | null
  city: string | null
  salary_min: number | null
  salary_max: number | null
  similarity_score: number
  common_skills: string[]
}

export interface JobSimilarResponse {
  source_job_id: number
  similar_jobs: JobSimilarItem[]
  total: number
}

export const analyzeJobMatch = async (
  jobId: number,
  payload: JobMatchRequest = {},
): Promise<JobMatchResponse> =>
  apiRequest<JobMatchResponse>(`/jobs/${jobId}/match`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const getSimilarJobs = async (
  jobId: number,
  topN: number = 5,
): Promise<JobSimilarResponse> =>
  apiRequest<JobSimilarResponse>(`/jobs/${jobId}/similar`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ top_n: topN }),
  })
