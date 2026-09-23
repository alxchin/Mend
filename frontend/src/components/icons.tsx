import type { SVGProps } from 'react'

export type IconProps = SVGProps<SVGSVGElement>

const base = {
  width: 20,
  height: 20,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
}

export function LogoMark(props: IconProps) {
  return (
    <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2.3} strokeLinecap="round" strokeLinejoin="round" {...props}>
      <path d="M3 15 7 5l4 9 3-6 3 8 4-11" />
    </svg>
  )
}

export function DenoiseIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11Z" />
    </svg>
  )
}

export function MedianIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="6" cy="6" r="1.6" />
      <circle cx="12" cy="6" r="1.6" />
      <circle cx="18" cy="6" r="1.6" />
      <circle cx="6" cy="12" r="1.6" />
      <circle cx="12" cy="12" r="2.4" fill="currentColor" />
      <circle cx="18" cy="12" r="1.6" />
      <circle cx="6" cy="18" r="1.6" />
      <circle cx="12" cy="18" r="1.6" />
      <circle cx="18" cy="18" r="1.6" />
    </svg>
  )
}

export function SharpenIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M13 2 4 14h6l-1 8 9-12h-6l1-8Z" />
    </svg>
  )
}

export function ClaheIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="12" cy="12" r="8" />
      <path d="M12 4a8 8 0 0 1 0 16Z" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function FftIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="M3 18V10M8 18V5M13 18v-9M18 18v-6M21 18v-3" />
    </svg>
  )
}

export function BlurIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <circle cx="12" cy="12" r="5" />
      <path d="M3 8h4M3 12h3M3 16h4M17 8h4M18 12h3M17 16h4" />
    </svg>
  )
}

export function WienerIcon(props: IconProps) {
  return (
    <svg {...base} {...props}>
      <path d="m5 19 9-9" />
      <path d="M14 10 19 5" />
      <path d="M15 4h4v4" />
      <path d="M5 13v2h2" />
    </svg>
  )
}
