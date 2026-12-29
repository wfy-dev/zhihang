import { apiRequest } from './http'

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

export interface HrDashboardResponse {
  metrics: DashboardMetricItem[]
  recent_jobs: JobItem[]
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

export const getHrDashboard = async (): Promise<HrDashboardResponse> => apiRequest<HrDashboardResponse>('/dashboard/hr')

export const listHrJobs = async (params: {
  page?: number
  page_size?: number
  keyword?: string
  city?: string
  category?: string
  status?: string
  mine?: boolean
} = {}): Promise<JobListResponse> =>
  apiRequest<JobListResponse>(
    `/jobs${buildQuery({
      pageNum: params.page,
      pageSize: params.page_size,
      keyword: params.keyword,
      city: params.city,
      category: params.category,
      status: params.status,
      mine: params.mine ?? true,
    })}`,
  )

export const createHrJob = async (payload: {
  title: string
  category?: string
  description?: string
  requirements?: string
  salary_type?: string
  salary_min?: number
  salary_max?: number
  city?: string
  experience_required?: string
  education_required?: string
  status?: string
  close_time?: string
  company_id?: number
}): Promise<JobItem> =>
  apiRequest<JobItem>('/jobs', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const updateHrJobStatus = async (jobId: number, status: string): Promise<JobItem> =>
  apiRequest<JobItem>(`/jobs/${jobId}/status`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ status }),
  })

export const listHrApplications = async (params: {
  page?: number
  page_size?: number
  status?: string
  job_id?: number
} = {}): Promise<ApplicationListResponse> =>
  apiRequest<ApplicationListResponse>(
    `/applications${buildQuery({
      pageNum: params.page,
      pageSize: params.page_size,
      status: params.status,
      job_id: params.job_id,
    })}`,
  )

export const updateHrApplicationStatus = async (
  applicationId: number,
  payload: { status: string; remark?: string },
): Promise<ApplicationDetailResponse> =>
  apiRequest<ApplicationDetailResponse>(`/applications/${applicationId}/status`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const getHrApplicationDetail = async (applicationId: number): Promise<ApplicationDetailResponse> =>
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
