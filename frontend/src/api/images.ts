import { apiFileUrl, apiGet, apiUpload } from './client'
import type { ImageOut } from '../types'

export function uploadImage(file: File): Promise<ImageOut> {
  return apiUpload<ImageOut>('/images', file)
}

export function listSampleImages(): Promise<ImageOut[]> {
  return apiGet<ImageOut[]>('/images/samples')
}

export function getImage(id: number): Promise<ImageOut> {
  return apiGet<ImageOut>(`/images/${id}`)
}

export function imageFileUrl(id: number): string {
  return apiFileUrl(`/images/${id}/file`)
}
