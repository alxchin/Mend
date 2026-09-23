import { experimentResultUrl } from '../api/experiments'
import { imageFileUrl } from '../api/images'
import { BeforeAfterSlider } from './BeforeAfterSlider'
import { Histogram } from './Histogram'
import { HeroVisual } from './HeroVisual'
import { SpectrumBars } from './SpectrumBars'
import { ALGORITHM_ICONS } from './algorithmIcons'
import { WienerIcon } from './icons'
import type { AlgorithmSpec, ExperimentRunResponse, ImageOut } from '../types'

type BackendStatus = 'checking' | 'ok' | 'unreachable'

interface LastRun {
  inputImageId: number
  response: ExperimentRunResponse
}

interface Props {
  status: BackendStatus
  algorithms: AlgorithmSpec[]
  selectedAlgorithm: string
  image: ImageOut | null
  lastRun: LastRun | null
  running: boolean
  onFilterPick: (name: string) => void
}

export function Hero({ status, algorithms, selectedAlgorithm, image, lastRun, running, onFilterPick }: Props) {
  const demoReady = image != null && lastRun != null

  return (
    <header className="hero" id="top">
      <div className="hero-copy">
        <p className="hero-kicker">
          <span className="status-dot" data-status={status} aria-hidden="true" />
          {status === 'checking' && 'Connecting to backend…'}
          {status === 'ok' && 'An interactive image-processing lab'}
          {status === 'unreachable' && 'Backend unreachable — start the API to continue'}
        </p>
        <h1>
          Learn image processing
          <br />
          by <span className="hero-highlight">seeing it happen.</span>
        </h1>
        <p className="hero-sub">
          Explore denoising, sharpening, contrast enhancement, FFT analysis, and Wiener
          deconvolution — implemented from the math up, with PSNR/SSIM/MSE to prove a
          reconstruction actually helped.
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

      {demoReady ? (
        <div className="hero-demo">
          <div className="hero-demo-filters" role="group" aria-label="Apply filter">
            <p className="hero-demo-filters-label">Apply filter</p>
            <div className="hero-filter-list">
              {algorithms.map((alg) => {
                const Icon = ALGORITHM_ICONS[alg.name] ?? WienerIcon
                const active = alg.name === selectedAlgorithm
                return (
                  <button
                    type="button"
                    key={alg.name}
                    className={`hero-filter-btn${active ? ' hero-filter-btn-active' : ''}`}
                    onClick={() => onFilterPick(alg.name)}
                    disabled={running}
                  >
                    <Icon width={14} height={14} />
                    {alg.label}
                  </button>
                )
              })}
            </div>
          </div>

          <div className={`hero-demo-media${running ? ' hero-demo-media-loading' : ''}`}>
            <BeforeAfterSlider
              beforeUrl={imageFileUrl(lastRun.inputImageId)}
              afterUrl={experimentResultUrl(lastRun.response.experiment.id)}
            />
            {running && <span className="spinner hero-demo-spinner" aria-hidden="true" />}
          </div>

          <div className="hero-demo-charts">
            <div className="hero-demo-chart">
              <p className="hero-demo-chart-label">Histogram</p>
              <Histogram
                compact
                key={lastRun.response.experiment.id}
                beforeUrl={imageFileUrl(lastRun.inputImageId)}
                afterUrl={experimentResultUrl(lastRun.response.experiment.id)}
              />
            </div>
            <div className="hero-demo-chart">
              <p className="hero-demo-chart-label">FFT spectrum</p>
              <SpectrumBars />
            </div>
          </div>

          <p className="hero-demo-caption">Same image. A clearer story.</p>
        </div>
      ) : (
        <HeroVisual />
      )}
    </header>
  )
}
