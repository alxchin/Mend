export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

async function unwrap<T>(res: Response, method: string, path: string): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    const detail = body && typeof body === 'object' && 'detail' in body ? body.detail : res.statusText
    throw new Error(`${method} ${path} failed: ${res.status} ${detail}`)
  }
  return res.json() as Promise<T>
}

export async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`)
  return unwrap<T>(res, 'GET', path)
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  return unwrap<T>(res, 'POST', path)
}

export async function apiUpload<T>(path: string, file: File): Promise<T> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${API_URL}${path}`, { method: 'POST', body: formData })
  return unwrap<T>(res, 'POST', path)
}

export function apiFileUrl(path: string): string {
  return `${API_URL}${path}`
}
