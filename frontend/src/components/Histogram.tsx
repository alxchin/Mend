import { useEffect, useState } from 'react'
import { BIN_COUNT, binRange, loadHistogramStats, type HistogramStats } from '../lib/histogram'

interface Props {
  beforeUrl: string
  afterUrl: string
  compact?: boolean
}

const CHART_WIDTH = BIN_COUNT
const CHART_HEIGHT = 100

function fmt(value: number, digits = 1): string {
  return value.toFixed(digits)
}

export function Histogram({ beforeUrl, afterUrl, compact = false }: Props) {
  const [before, setBefore] = useState<HistogramStats | null>(null)
  const [after, setAfter] = useState<HistogramStats | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    Promise.all([loadHistogramStats(beforeUrl), loadHistogramStats(afterUrl)])
      .then(([b, a]) => {
        if (cancelled) return
        setBefore(b)
        setAfter(a)
      })
      .catch((err) => {
        if (cancelled) return
        setError(err instanceof Error ? err.message : 'Failed to compute histogram')
      })

    return () => {
      cancelled = true
    }
  }, [beforeUrl, afterUrl])

  if (error) return <p className="error">{error}</p>
  if (!before || !after) return <p className="hint">Computing histogram…</p>

  const maxCount = Math.max(...before.bins, ...after.bins, 1)
  const linePoints = after.bins
    .map((count, i) => {
      const x = i + 0.5
      const y = CHART_HEIGHT - (count / maxCount) * CHART_HEIGHT
      return `${x},${y}`
    })
    .join(' ')

  return (
    <div className={`histogram${compact ? ' histogram-compact' : ''}`}>
      <svg
        viewBox={`0 0 ${CHART_WIDTH} ${CHART_HEIGHT}`}
        className="histogram-svg"
        preserveAspectRatio="none"
        role="img"
        aria-label="Pixel intensity histogram comparing the image before and after processing"
      >
        <defs>
          <linearGradient id="histGradient" gradientUnits="userSpaceOnUse" x1={0} y1={0} x2={CHART_WIDTH} y2={0}>
            <stop offset="0%" className="hist-gradient-stop-1" />
            <stop offset="100%" className="hist-gradient-stop-2" />
          </linearGradient>
        </defs>
        <line x1={0} y1={CHART_HEIGHT} x2={CHART_WIDTH} y2={CHART_HEIGHT} className="histogram-baseline" />
        {before.bins.map((count, i) => {
          const h = (count / maxCount) * CHART_HEIGHT
          return (
            <rect
              key={i}
              x={i}
              y={CHART_HEIGHT - h}
              width={1}
              height={h}
              className="histogram-bar-before"
            >
              <title>
                {`Intensity ${binRange(i).join('–')}: ${count} px before, ${after.bins[i]} px after`}
              </title>
            </rect>
          )
        })}
        <polyline points={linePoints} className="histogram-line-after" />
      </svg>
      {!compact && (
        <>
          <div className="histogram-legend">
            <span className="legend-item">
              <span className="legend-swatch legend-swatch-area" /> Before (area)
            </span>
            <span className="legend-item">
              <span className="legend-swatch legend-swatch-line" /> After (line)
            </span>
          </div>
          <dl className="metrics-grid">
            <div>
              <dt>Before mean ± std</dt>
              <dd>
                {fmt(before.mean)} ± {fmt(before.std)}
              </dd>
            </div>
            <div>
              <dt>After mean ± std</dt>
              <dd>
                {fmt(after.mean)} ± {fmt(after.std)}
              </dd>
            </div>
            <div>
              <dt>Before range</dt>
              <dd>
                {before.min}–{before.max}
              </dd>
            </div>
            <div>
              <dt>After range</dt>
              <dd>
                {after.min}–{after.max}
              </dd>
            </div>
          </dl>
        </>
      )}
    </div>
  )
}
