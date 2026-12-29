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
const SESSION_STORAGE_KEY = 'zhihang.hr.auth.session'

const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(`${API_BASE}${path}`, init)
  if (!response.ok) {
    let message = `请求失败（${response.status}）`
    try {
      const body = await response.json()
      if (body?.detail) {
        message = String(body.detail)
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(message)
  }
  return response.json() as Promise<T>
}

const ensureHrRole = (response: AuthResponse): AuthResponse => {
  const roleType = response.user.role_type
  if (roleType === 'hr' || roleType === 'admin') {
    return response
  }
  throw new Error('当前账号不是HR角色，请使用HR账号登录。')
}

export const loginWithPassword = async (account: string, password: string): Promise<AuthResponse> => {
  const response = await request<AuthResponse>('/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ account, password }),
  })
  return ensureHrRole(response)
}

export const registerHrWithPassword = async (payload: {
  username: string
  password: string
  email?: string
  phone?: string
}): Promise<AuthResponse> => {
  const response = await request<AuthResponse>('/auth/register', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ ...payload, role_type: 'hr' }),
  })
  return ensureHrRole(response)
}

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
    if (parsed.user?.role_type !== 'hr' && parsed.user?.role_type !== 'admin') {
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
