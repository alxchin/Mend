import { apiGet, apiPost } from './client'
import type { AuthResponse, UserOut } from '../types'

export function signup(email: string, password: string): Promise<AuthResponse> {
  return apiPost<AuthResponse>('/auth/signup', { email, password })
}

export function login(email: string, password: string): Promise<AuthResponse> {
  return apiPost<AuthResponse>('/auth/login', { email, password })
}

export function logout(): Promise<{ status: string }> {
  return apiPost<{ status: string }>('/auth/logout', {})
}

export function getMe(): Promise<UserOut> {
  return apiGet<UserOut>('/auth/me')
}
