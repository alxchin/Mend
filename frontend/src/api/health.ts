import { apiGet } from './client'

export interface HealthStatus {
  status: string
}

export function getHealth(): Promise<HealthStatus> {
  return apiGet<HealthStatus>('/health')
}
