import { apiGet } from './client'
import type { AlgorithmSpec } from '../types'

export function listAlgorithms(): Promise<AlgorithmSpec[]> {
  return apiGet<AlgorithmSpec[]>('/algorithms')
}
