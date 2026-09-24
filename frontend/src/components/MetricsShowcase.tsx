import { experimentResultUrl } from '../api/experiments'
import { imageFileUrl } from '../api/images'
import { Histogram } from './Histogram'
import { SpectrumBars } from './SpectrumBars'
import { ClockIcon, DeltaIcon, GaugeIcon, TargetIcon } from './icons'
import type { ExperimentRunResponse } from '../types'

interface LastRun {
  inputImageId: number
  response: ExperimentRunResponse
}

interface Props {
  lastRun: LastRun | null
}

function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v))
}

export function MetricsShowcase({ lastRun }: Props) {
  const step = lastRun?.response.experiment.steps[0]
  const hasReference = lastRun?.response.experiment.reference_image_id != null

  return (
    <section className="metrics-showcase" aria-label="What Mend measures">
      <p className="section-kicker">Measure what matters</p>
      <h2 className="section-heading">Live output, not just a filter.</h2>
      <p className="metrics-note">
        These are the actual numbers from the demo above, not example data. PSNR/SSIM/MSE need a known-clean
        reference, so they appear after a degradation experiment like Simulate Blur → Wiener Deconvolution.
      </p>

      <div className="metrics-strip">
        <div className="metric-live-card">
          <span className="metric-live-icon">
            <GaugeIcon />
          </span>
          <div className="metric-live-body">
            <span className="metric-live-label">PSNR</span>
            <span className="metric-live-value">
              {step?.psnr != null ? step.psnr.toFixed(1) : 'N/A'}
              <small>dB</small>
            </span>
            <div className="metric-live-bar">
              <div className="metric-live-fill" style={{ width: `${clamp01((step?.psnr ?? 0) / 40) * 100}%` }} />
            </div>
          </div>
        </div>

        <div className="metric-live-card">
          <span className="metric-live-icon">
            <TargetIcon />
          </span>
          <div className="metric-live-body">
            <span className="metric-live-label">SSIM</span>
            <span className="metric-live-value">{step?.ssim != null ? step.ssim.toFixed(3) : 'N/A'}</span>
            <div className="metric-live-bar">
              <div className="metric-live-fill" style={{ width: `${clamp01(step?.ssim ?? 0) * 100}%` }} />
            </div>
          </div>
        </div>

        <div className="metric-live-card">
          <span className="metric-live-icon">
            <DeltaIcon />
          </span>
          <div className="metric-live-body">
            <span className="metric-live-label">MSE</span>
            <span className="metric-live-value">{step?.mse != null ? step.mse.toFixed(1) : 'N/A'}</span>
            <div className="metric-live-bar">
              <div
                className="metric-live-fill"
                style={{ width: `${clamp01(1 - (step?.mse ?? 0) / 800) * 100}%` }}
              />
            </div>
          </div>
        </div>

        <div className="metric-live-card">
          <span className="metric-live-icon">
            <ClockIcon />
          </span>
          <div className="metric-live-body">
            <span className="metric-live-label">Processing time</span>
            <span className="metric-live-value">
              {step?.processing_time_ms != null ? step.processing_time_ms.toFixed(0) : 'N/A'}
              <small>ms</small>
            </span>
          </div>
        </div>
      </div>

      {!hasReference && (
        <p className="metrics-note metrics-note-small">
          Waiting for a reference-backed run to populate these. This loads automatically from the demo above.
        </p>
      )}

      <div className="metrics-charts">
        <div className="metrics-chart-card">
          <p className="metrics-chart-label">Pixel histogram</p>
          {lastRun ? (
            <Histogram
              compact
              key={lastRun.response.experiment.id}
              beforeUrl={imageFileUrl(lastRun.inputImageId)}
              afterUrl={experimentResultUrl(lastRun.response.experiment.id)}
            />
          ) : (
            <div className="metrics-chart-placeholder" />
          )}
        </div>
        <div className="metrics-chart-card metrics-chart-fft">
          <p className="metrics-chart-label">FFT magnitude spectrum</p>
          <div className="metrics-fft-visual">
            <SpectrumBars />
          </div>
        </div>
      </div>
    </section>
  )
}
