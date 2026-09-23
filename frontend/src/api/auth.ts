import { apiGet, apiPost } from './client'
import type { AuthResponse, LoginResponse, UserOut } from '../types'

export function signup(email: string, password: string): Promise<AuthResponse> {
  return apiPost<AuthResponse>('/auth/signup', { email, password })
}

export function login(email: string, password: string): Promise<LoginResponse> {
  return apiPost<LoginResponse>('/auth/login', { email, password })
}

export function logout(): Promise<{ status: string }> {
  return apiPost<{ status: string }>('/auth/logout', {})
}

export function getMe(): Promise<UserOut> {
  return apiGet<UserOut>('/auth/me')
}

export function verifyEmail(token: string): Promise<UserOut> {
  return apiPost<UserOut>('/auth/verify-email', { token })
}

export function resendVerification(): Promise<{ status: string }> {
  return apiPost<{ status: string }>('/auth/resend-verification', {})
}

export function requestPasswordReset(email: string): Promise<{ status: string }> {
  return apiPost<{ status: string }>('/auth/request-password-reset', { email })
}

export function resetPassword(token: string, newPassword: string): Promise<{ status: string }> {
  return apiPost<{ status: string }>('/auth/reset-password', { token, new_password: newPassword })
}
