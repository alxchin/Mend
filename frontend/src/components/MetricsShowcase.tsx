import { ClockIcon, DeltaIcon, FftIcon, GaugeIcon, HistogramIcon, TargetIcon } from './icons'
import type { IconProps } from './icons'
import type { ReactElement } from 'react'

interface Metric {
  icon: (props: IconProps) => ReactElement
  label: string
  description: string
  conditional?: boolean
}

const METRICS: Metric[] = [
  {
    icon: GaugeIcon,
    label: 'PSNR',
    description: 'Peak signal-to-noise ratio, in dB — how close the result is to a known-clean reference.',
    conditional: true,
  },
  {
    icon: TargetIcon,
    label: 'SSIM',
    description: 'Structural similarity, 0 to 1 — how well structure and contrast are preserved, not just pixel values.',
    conditional: true,
  },
  {
    icon: DeltaIcon,
    label: 'MSE',
    description: 'Mean squared error against the reference — the raw pixel-level distance the other two metrics build on.',
    conditional: true,
  },
  {
    icon: HistogramIcon,
    label: 'Histogram',
    description: 'A 64-bin luminance histogram, computed client-side, comparing intensity distribution before and after.',
  },
  {
    icon: FftIcon,
    label: 'FFT spectrum',
    description: "The image's 2D Fourier transform — reveals dominant spatial frequencies and periodic structure.",
  },
  {
    icon: ClockIcon,
    label: 'Processing time',
    description: 'How long the algorithm actually took to run, measured server-side in milliseconds.',
  },
]

export function MetricsShowcase() {
  return (
    <section className="metrics-showcase" aria-label="What Mend measures">
      <p className="section-kicker">Measure what matters</p>
      <h2 className="section-heading">More than a visual filter.</h2>
      <p className="metrics-note">
        PSNR, SSIM, and MSE need a known-clean reference — they appear automatically after a degradation experiment
        like Simulate Blur → Wiener Deconvolution. Histogram, FFT spectrum, and processing time are always available.
      </p>
      <div className="metrics-showcase-grid">
        {METRICS.map((metric, i) => (
          <div className="metric-card" key={metric.label} style={{ animationDelay: `${0.05 * i}s` }}>
            <span className={`metric-icon${metric.conditional ? ' metric-icon-conditional' : ''}`}>
              <metric.icon />
            </span>
            <span className="metric-label">{metric.label}</span>
            <span className="metric-desc">{metric.description}</span>
          </div>
        ))}
      </div>
    </section>
  )
}
