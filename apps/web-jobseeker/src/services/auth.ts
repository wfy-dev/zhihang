export interface AuthUser {
  user_id: number
  username: string
  phone?: string | null
  email?: string | null
  role_type: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: AuthUser
}

export interface AuthSession {
  access_token: string
  token_type: string
  expires_in: number
  issued_at: number
  user: AuthUser
}

const DEFAULT_API_BASE = '/api'
const API_BASE = (import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE).replace(/\/+$/, '')
const SESSION_STORAGE_KEY = 'zhihang.auth.session'

const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(`${API_BASE}${path}`, init)
  if (!response.ok) {
    let message = `请求失败（${response.status}）`
    try {
      const body = await response.json()
      if (body?.detail) {
        message = formatApiDetail(body.detail)
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(message)
  }
  return response.json() as Promise<T>
}

const formatApiDetail = (detail: unknown): string => {
  if (typeof detail === 'string') {
    return detail
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (item && typeof item === 'object' && 'msg' in item) {
          const record = item as { loc?: unknown[]; msg?: string }
          const field = Array.isArray(record.loc) ? record.loc.slice(1).join('.') : ''
          return field ? `${field}: ${record.msg}` : String(record.msg)
        }
        return String(item)
      })
      .join('；')
  }
  if (detail && typeof detail === 'object') {
    return JSON.stringify(detail)
  }
  return String(detail)
}

export const loginWithPassword = async (account: string, password: string): Promise<AuthResponse> =>
  request<AuthResponse>('/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ account, password }),
  })

export const registerWithPassword = async (payload: {
  username: string
  password: string
  email?: string
  phone?: string
}): Promise<AuthResponse> =>
  request<AuthResponse>('/auth/register', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

export const saveSession = (response: AuthResponse): void => {
  const session: AuthSession = {
    access_token: response.access_token,
    token_type: response.token_type,
    expires_in: response.expires_in,
    user: response.user,
    issued_at: Date.now(),
  }
  localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(session))
}

export const clearSession = (): void => {
  localStorage.removeItem(SESSION_STORAGE_KEY)
}

export const getSession = (): AuthSession | null => {
  const raw = localStorage.getItem(SESSION_STORAGE_KEY)
  if (!raw) {
    return null
  }
  try {
    const parsed = JSON.parse(raw) as AuthSession
    if (!parsed?.access_token || !parsed?.issued_at || !parsed?.expires_in) {
      return null
    }
    return parsed
  } catch {
    return null
  }
}

export const hasValidSession = (): boolean => {
  const session = getSession()
  if (!session) {
    return false
  }
  const expiresAt = session.issued_at + session.expires_in * 1000
  if (Date.now() >= expiresAt) {
    clearSession()
    return false
  }
  return true
}
