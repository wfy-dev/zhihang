import { getSession } from './auth'

const DEFAULT_API_BASE = '/api'
const API_BASE = (import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE).replace(/\/+$/, '')

const resolveErrorMessage = async (response: Response): Promise<string> => {
  let message = `请求失败（${response.status}）`
  try {
    const payload = await response.json()
    if (payload?.detail) {
      message = String(payload.detail)
    }
  } catch {
    // ignore parse error
  }
  return message
}

export const apiRequest = async <T>(
  path: string,
  init: RequestInit = {},
  options: { auth?: boolean } = { auth: true },
): Promise<T> => {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  const headers = new Headers(init.headers || {})
  const needAuth = options.auth !== false

  if (needAuth) {
    const token = getSession()?.access_token
    if (!token) {
      throw new Error('登录状态已失效，请重新登录。')
    }
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(`${API_BASE}${normalizedPath}`, {
    ...init,
    headers,
  })
  if (!response.ok) {
    throw new Error(await resolveErrorMessage(response))
  }
  if (response.status === 204) {
    return undefined as T
  }
  return response.json() as Promise<T>
}
