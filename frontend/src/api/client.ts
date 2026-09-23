export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const TOKEN_STORAGE_KEY = 'mend_auth_token'
let cachedToken: string | null | undefined

export function getAuthToken(): string | null {
  if (cachedToken !== undefined) return cachedToken
  try {
    cachedToken = localStorage.getItem(TOKEN_STORAGE_KEY)
  } catch {
    cachedToken = null
  }
  return cachedToken
}

export function setAuthToken(token: string | null): void {
  cachedToken = token
  try {
    if (token) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token)
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY)
    }
  } catch {
    // Best-effort persistence — an in-memory cache still works this session.
  }
}

function authHeaders(): Record<string, string> {
  const token = getAuthToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function unwrap<T>(res: Response, method: string, path: string): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    const detail = body && typeof body === 'object' && 'detail' in body ? body.detail : res.statusText
    throw new Error(`${method} ${path} failed: ${res.status} ${detail}`)
  }
  return res.json() as Promise<T>
}

export async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { headers: authHeaders() })
  return unwrap<T>(res, 'GET', path)
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify(body),
  })
  return unwrap<T>(res, 'POST', path)
}

export async function apiUpload<T>(path: string, file: File): Promise<T> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${API_URL}${path}`, { method: 'POST', body: formData, headers: authHeaders() })
  return unwrap<T>(res, 'POST', path)
}

export function apiFileUrl(path: string): string {
  return `${API_URL}${path}`
}
