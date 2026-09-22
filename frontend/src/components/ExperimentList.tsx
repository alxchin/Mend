import { useEffect, useState } from 'react'
import { listExperiments } from '../api/experiments'
import type { Experiment } from '../types'

interface Props {
  refreshSignal: number
  onReload: (experiment: Experiment) => void
}

export function ExperimentList({ refreshSignal, onReload }: Props) {
  const [experiments, setExperiments] = useState<Experiment[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [manualTick, setManualTick] = useState(0)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError(null)
    listExperiments(50, 0)
      .then((list) => {
        if (!cancelled) setExperiments([...list].reverse())
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load experiments')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [refreshSignal, manualTick])

  return (
    <div className="panel">
      <div className="panel-header-row">
        <h2>Past experiments</h2>
        <button type="button" onClick={() => setManualTick((t) => t + 1)} disabled={loading}>
          {loading && <span className="spinner" aria-hidden="true" />}
          {loading ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {experiments.length === 0 && !loading && !error && (
        <p className="hint">No experiments saved yet — run one above and it'll show up here.</p>
      )}

      {experiments.length > 0 && (
        <ul className="experiment-list">
          {experiments.map((exp) => {
            const step = exp.steps[0]
            return (
              <li key={exp.id} className="experiment-row">
                <div className="experiment-info">
                  <span className="experiment-algo">{step?.algorithm_name ?? 'unknown algorithm'}</span>
                  <span className="hint">
                    image #{exp.image_id} · {new Date(exp.created_at).toLocaleString()}
                    {step?.psnr != null && ` · PSNR ${step.psnr.toFixed(1)} dB`}
                  </span>
                </div>
                <button type="button" onClick={() => onReload(exp)}>
                  Reload
                </button>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}
