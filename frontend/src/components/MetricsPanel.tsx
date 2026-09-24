import type { ExperimentStep } from '../types'

interface Props {
  step: ExperimentStep
  hasReference: boolean
}

function fmt(value: number | null, digits = 2): string {
  return value === null ? 'N/A' : value.toFixed(digits)
}

export function MetricsPanel({ step, hasReference }: Props) {
  return (
    <div className="panel">
      <h2>Metrics</h2>
      <dl className="metrics-grid">
        <div>
          <dt>Processing time</dt>
          <dd>{fmt(step.processing_time_ms, 1)} ms</dd>
        </div>
        <div>
          <dt>PSNR</dt>
          <dd>{fmt(step.psnr)} dB</dd>
        </div>
        <div>
          <dt>SSIM</dt>
          <dd>{fmt(step.ssim, 3)}</dd>
        </div>
        <div>
          <dt>MSE</dt>
          <dd>{fmt(step.mse)}</dd>
        </div>
      </dl>
      {!hasReference && (
        <p className="hint">
          PSNR, SSIM, and MSE require a known clean reference image, so they're unavailable for an
          arbitrary uploaded image. They appear when comparing a reconstruction against the clean
          source in a synthetic degradation experiment.
        </p>
      )}
    </div>
  )
}
