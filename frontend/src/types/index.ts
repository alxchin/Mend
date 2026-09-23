export interface UserOut {
  id: number
  email: string
  email_verified: boolean
}

export interface AuthResponse {
  // Both null when signup is called with an already-registered email --
  // the backend deliberately doesn't reveal that via a distinct response.
  token: string | null
  user: UserOut | null
}

export interface LoginResponse {
  token: string
  user: UserOut
}

export interface ImageOut {
  id: number
  filename: string
  uploaded_at: string
  width: number
  height: number
  channels: number
  is_sample: boolean
  source_attribution: string | null
}

export interface ParamSpec {
  name: string
  type: 'float' | 'int'
  default: number
  min: number
  max: number
  step: number
  help: string
}

export interface AlgorithmSpec {
  name: string
  label: string
  description: string
  params: ParamSpec[]
}

export interface ExperimentStep {
  id: number
  order_index: number
  algorithm_name: string
  params: Record<string, number>
  psnr: number | null
  ssim: number | null
  mse: number | null
  processing_time_ms: number | null
}

export interface Experiment {
  id: number
  image_id: number
  reference_image_id: number | null
  created_at: string
  notes: string | null
  steps: ExperimentStep[]
}

export interface ExperimentRunRequest {
  image_id: number
  algorithm: string
  params?: Record<string, number>
  reference_image_id?: number | null
}

export interface ExperimentRunResponse {
  experiment: Experiment
  generated_image_id: number | null
  generated_reference_image_id: number | null
}
