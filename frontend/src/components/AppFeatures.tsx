import { CompareIcon, FftIcon, GaugeIcon, HistoryIcon, ImagesIcon, TuneIcon } from './icons'
import type { IconProps } from './icons'
import type { ReactElement } from 'react'

interface Feature {
  icon: (props: IconProps) => ReactElement
  title: string
  description: string
}

const FEATURES: Feature[] = [
  {
    icon: TuneIcon,
    title: 'Interactive reconstruction',
    description: 'Adjust parameters and watch results update in real time.',
  },
  {
    icon: FftIcon,
    title: 'Frequency playground',
    description: 'Explore the frequency domain with FFT magnitude spectrum visualization.',
  },
  {
    icon: HistoryIcon,
    title: 'Save experiments',
    description: 'Every run is saved automatically, so you can reload any past experiment with one click.',
  },
  {
    icon: CompareIcon,
    title: 'Compare results',
    description: 'Side-by-side before/after with an interactive draggable slider.',
  },
  {
    icon: ImagesIcon,
    title: 'Sample datasets',
    description: 'Try curated images spanning benchmark, portrait, and microscopy domains.',
  },
  {
    icon: GaugeIcon,
    title: 'Metrics & analysis',
    description: 'Get PSNR, SSIM, MSE, histograms, and processing time automatically.',
  },
]

export function AppFeatures() {
  return (
    <section className="app-features" id="features" aria-label="What Mend offers">
      <p className="section-kicker">Powerful features</p>
      <h2 className="section-heading">More than just filters.</h2>
      <p className="section-subtitle">A complete, interactive lab for image reconstruction and analysis.</p>
      <div className="app-features-grid">
        {FEATURES.map((feature, i) => (
          <div className="showcase-card app-feature-card" key={feature.title} style={{ animationDelay: `${0.05 * i}s` }}>
            <span className="showcase-icon">
              <feature.icon />
            </span>
            <span className="showcase-label">{feature.title}</span>
            <span className="showcase-desc">{feature.description}</span>
          </div>
        ))}
      </div>
    </section>
  )
}
