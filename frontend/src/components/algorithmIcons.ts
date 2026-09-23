import type { ReactElement } from 'react'
import {
  BlurIcon,
  ClaheIcon,
  DenoiseIcon,
  FftIcon,
  MedianIcon,
  SharpenIcon,
  WienerIcon,
  type IconProps,
} from './icons'

export const ALGORITHM_ICONS: Record<string, (props: IconProps) => ReactElement> = {
  gaussian_denoise: DenoiseIcon,
  median_denoise: MedianIcon,
  unsharp_mask: SharpenIcon,
  clahe: ClaheIcon,
  fft_view: FftIcon,
  simulate_blur: BlurIcon,
  wiener_deconvolve: WienerIcon,
}
