import { experimentResultUrl } from '../api/experiments'
import { imageFileUrl } from '../api/images'
import { BeforeAfterSlider } from './BeforeAfterSlider'
import { Histogram } from './Histogram'
import { SpectrumBars } from './SpectrumBars'
import { ALGORITHM_ICONS } from './algorithmIcons'
import { WienerIcon } from './icons'
import type { AlgorithmSpec, ExperimentRunResponse, ImageOut } from '../types'

type BackendStatus = 'checking' | 'ok' | 'unreachable'

interface LastRun {
  inputImageId: number
  response: ExperimentRunResponse
}

// Short landing-page labels for a curated subset of the real algorithms --
// full names/descriptions only appear in the actual playground below.
const HERO_FILTERS = [
  { name: 'median_denoise', label: 'Denoise' },
  { name: 'unsharp_mask', label: 'Sharpen' },
  { name: 'clahe', label: 'CLAHE' },
  { name: 'fft_view', label: 'FFT' },
  { name: 'wiener_deconvolve', label: 'Wiener' },
]

// A real result from the same blur -> Wiener pipeline the live demo runs
// (chelsea.png, sigma 3.5, psf 21, noise 6, k 0.02), pre-rendered so the hero
// is populated instantly while a sleeping free-tier backend wakes up.
const STATIC_BEFORE_URL = '/hero-before.jpg'
const STATIC_AFTER_URL = '/hero-after.jpg'

interface Props {
  status: BackendStatus
  algorithms: AlgorithmSpec[]
  selectedAlgorithm: string
  image: ImageOut | null
  lastRun: LastRun | null
  running: boolean
  demoSettled: boolean
  onFilterPick: (name: string) => void
}

export function Hero({ status, algorithms, selectedAlgorithm, image, lastRun, running, demoSettled, onFilterPick }: Props) {
  const demoReady = demoSettled && image != null && lastRun != null
  const beforeUrl = demoReady ? imageFileUrl(lastRun.inputImageId) : STATIC_BEFORE_URL
  const afterUrl = demoReady ? experimentResultUrl(lastRun.response.experiment.id) : STATIC_AFTER_URL
  const chartKey = demoReady ? lastRun.response.experiment.id : 'static'
  const availableNames = new Set(algorithms.map((a) => a.name))
  // Until the algorithm list has loaded, show the whole set (disabled) so the
  // static preview looks complete instead of having an empty filter row.
  const heroFilters = algorithms.length > 0 ? HERO_FILTERS.filter((f) => availableNames.has(f.name)) : HERO_FILTERS

  return (
    <header className="hero" id="top">
      <div className="hero-copy">
        <p className="hero-kicker">
          <span className="status-dot" data-status={status} aria-hidden="true" />
          {status === 'checking' && 'Waking up the server — first visit can take up to a minute…'}
          {status === 'ok' && 'An interactive image-processing lab'}
          {status === 'unreachable' && "Can't reach the server right now — please try again in a moment"}
        </p>
        <h1>
          Learn image processing
          <br />
          by <span className="hero-highlight">seeing it happen.</span>
        </h1>
        <p className="hero-sub">
          Explore denoising, sharpening, frequency analysis, and image reconstruction directly
          in your browser.
        </p>
        <div className="hero-ctas">
          <a className="btn-primary" href="#playground">
            Launch Playground →
          </a>
          <a className="btn-ghost" href="#features">
            Explore algorithms
          </a>
        </div>
        <ul className="hero-trust">
          <li>No installation. Just your browser.</li>
          <li>Real algorithms, real results.</li>
          <li>Built for learners and curious minds.</li>
        </ul>
      </div>

      <div className="hero-demo">
        <div className="hero-demo-filters" role="group" aria-label="Apply filter">
          <p className="hero-demo-filters-label">
            {demoReady ? 'Apply filter' : 'Apply filter — live demo loading…'}
          </p>
          <div className="hero-filter-list">
            {heroFilters.map((f) => {
              const Icon = ALGORITHM_ICONS[f.name] ?? WienerIcon
              const active = demoReady ? f.name === selectedAlgorithm : f.name === 'wiener_deconvolve'
              return (
                <button
                  type="button"
                  key={f.name}
                  className={`hero-filter-btn${active ? ' hero-filter-btn-active' : ''}`}
                  onClick={() => onFilterPick(f.name)}
                  disabled={running || !demoReady}
                >
                  <Icon width={13} height={13} />
                  {f.label}
                </button>
              )
            })}
          </div>
        </div>

        <div className={`hero-demo-media${running ? ' hero-demo-media-loading' : ''}`}>
          <BeforeAfterSlider compact beforeUrl={beforeUrl} afterUrl={afterUrl} />
          {running && <span className="spinner hero-demo-spinner" aria-hidden="true" />}
          {!demoReady && <span className="hero-demo-preview-tag">Sample preview</span>}
        </div>

        <div className="hero-demo-charts">
          <div className="hero-demo-chart">
            <p className="hero-demo-chart-label">Histogram</p>
            <Histogram compact key={chartKey} beforeUrl={beforeUrl} afterUrl={afterUrl} />
          </div>
          <div className="hero-demo-chart">
            <p className="hero-demo-chart-label">FFT spectrum</p>
            <SpectrumBars />
          </div>
        </div>
      </div>
    </header>
  )
}
