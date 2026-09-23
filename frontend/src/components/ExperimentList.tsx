import { useEffect, useState } from 'react'
import { listExperiments } from '../api/experiments'
import type { Experiment, UserOut } from '../types'

const PAGE_SIZE = 20

interface Props {
  user: UserOut | null
  refreshSignal: number
  onReload: (experiment: Experiment) => void
  onOpenAuth: () => void
}

export function ExperimentList({ user, refreshSignal, onReload, onOpenAuth }: Props) {
  const [experiments, setExperiments] = useState<Experiment[]>([])
  const [loading, setLoading] = useState(false)
  const [loadingMore, setLoadingMore] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [hasMore, setHasMore] = useState(false)
  const [manualTick, setManualTick] = useState(0)

  useEffect(() => {
    if (!user) return
    let cancelled = false
    setLoading(true)
    setError(null)
    // Backend returns newest-first, so page 1 (offset 0) is always the most
    // recent batch -- "Load older" below just walks further back in time.
    listExperiments(PAGE_SIZE, 0)
      .then((list) => {
        if (cancelled) return
        setExperiments(list)
        setHasMore(list.length === PAGE_SIZE)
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
  }, [user, refreshSignal, manualTick])

  async function handleLoadOlder() {
    setLoadingMore(true)
    setError(null)
    try {
      const older = await listExperiments(PAGE_SIZE, experiments.length)
      setExperiments((prev) => [...prev, ...older])
      setHasMore(older.length === PAGE_SIZE)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load older experiments')
    } finally {
      setLoadingMore(false)
    }
  }

  if (!user) {
    return (
      <div className="panel">
        <h2>Past experiments</h2>
        <p className="hint">Sign in to save and revisit your experiment history.</p>
        <button type="button" onClick={onOpenAuth}>
          Sign in
        </button>
      </div>
    )
  }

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

      {hasMore && (
        <button type="button" className="experiment-load-more" onClick={handleLoadOlder} disabled={loadingMore}>
          {loadingMore && <span className="spinner" aria-hidden="true" />}
          {loadingMore ? 'Loading…' : 'Load older experiments'}
        </button>
      )}
    </div>
  )
}
