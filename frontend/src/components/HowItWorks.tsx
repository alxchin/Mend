import { STATIC_AFTER_URL, STATIC_BEFORE_URL } from '../lib/heroAssets'
import type { CSSProperties } from 'react'
import { experimentResultUrl } from '../api/experiments'
import { imageFileUrl } from '../api/images'
import { BeforeAfterSlider } from './BeforeAfterSlider'
import type { AlgorithmSpec, ExperimentRunResponse, ImageOut } from '../types'

interface LastRun {
  inputImageId: number
  response: ExperimentRunResponse
}

interface Props {
  samples: ImageOut[]
  algorithms: AlgorithmSpec[]
  lastRun: LastRun | null
}

export function HowItWorks({ samples, algorithms, lastRun }: Props) {
  const paramSpec = algorithms.find((a) => a.name === 'wiener_deconvolve') ?? algorithms[0]
  const thumbs = samples.slice(0, 4)

  return (
    <section className="how-it-works" id="how-it-works" aria-label="How Mend works">
      <p className="section-kicker">How it works</p>
      <h2 className="section-heading">From image to insight in three steps.</h2>
      <div className="how-it-works-grid">
        <div className="how-step">
          <span className="how-step-number">1</span>
          <h3>Choose an image</h3>
          <p>Upload your own, or start from a sample.</p>
          <div className="how-step-visual how-step-stack" aria-hidden="true">
            {thumbs.map((s, i) => (
              <img
                key={s.id}
                src={imageFileUrl(s.id)}
                alt=""
                crossOrigin="anonymous"
                className="how-stack-thumb"
                style={{ '--i': i } as CSSProperties}
              />
            ))}
          </div>
          <span className="how-step-arrow" aria-hidden="true">
            →
          </span>
        </div>

        <div className="how-step">
          <span className="how-step-number">2</span>
          <h3>Tune the algorithm</h3>
          <p>Adjust real parameters and watch the result change.</p>
          <div className="how-step-visual how-step-params" aria-hidden="true">
            {paramSpec?.params.slice(0, 3).map((p) => (
              <div className="how-param-row" key={p.name}>
                <span className="how-param-name">{p.name}</span>
                <input type="range" disabled min={p.min} max={p.max} defaultValue={p.default} tabIndex={-1} />
              </div>
            ))}
          </div>
          <span className="how-step-arrow" aria-hidden="true">
            →
          </span>
        </div>

        <div className="how-step">
          <span className="how-step-number">3</span>
          <h3>Inspect the result</h3>
          <p>Compare before/after and review real metrics.</p>
          <div className="how-step-visual how-step-result">
            <BeforeAfterSlider
              compact
              beforeUrl={lastRun ? imageFileUrl(lastRun.inputImageId) : STATIC_BEFORE_URL}
              afterUrl={lastRun ? experimentResultUrl(lastRun.response.experiment.id) : STATIC_AFTER_URL}
            />
          </div>
        </div>
      </div>
    </section>
  )
}
