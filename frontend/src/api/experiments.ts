import { apiFileUrl, apiGet, apiPost } from './client'
import type { Experiment, ExperimentRunRequest, ExperimentRunResponse } from '../types'

export function runExperiment(payload: ExperimentRunRequest): Promise<ExperimentRunResponse> {
  return apiPost<ExperimentRunResponse>('/experiments/run', payload)
}

export function getExperiment(id: number): Promise<Experiment> {
  return apiGet<Experiment>(`/experiments/${id}`)
}

export function listExperiments(limit = 50, offset = 0): Promise<Experiment[]> {
  return apiGet<Experiment[]>(`/experiments?limit=${limit}&offset=${offset}`)
}

export function experimentResultUrl(id: number): string {
  return apiFileUrl(`/experiments/${id}/result`)
}

export function experimentResultDownloadUrl(id: number): string {
  return apiFileUrl(`/experiments/${id}/result?download=true`)
}
