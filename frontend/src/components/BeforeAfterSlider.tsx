import { useRef, useState } from 'react'
import type { PointerEvent as ReactPointerEvent } from 'react'

interface Props {
  beforeUrl: string
  afterUrl: string
  beforeLabel?: string
  afterLabel?: string
  compact?: boolean
}

export function BeforeAfterSlider({
  beforeUrl,
  afterUrl,
  beforeLabel = 'Before',
  afterLabel = 'After',
  compact = false,
}: Props) {
  const [percent, setPercent] = useState(50)
  const [dragging, setDragging] = useState(false)
  const frameRef = useRef<HTMLDivElement>(null)

  function percentFromClientX(clientX: number): number {
    const frame = frameRef.current
    if (!frame) return percent
    const rect = frame.getBoundingClientRect()
    const ratio = (clientX - rect.left) / rect.width
    return Math.min(100, Math.max(0, ratio * 100))
  }

  function handlePointerDown(e: ReactPointerEvent<HTMLDivElement>) {
    e.currentTarget.setPointerCapture(e.pointerId)
    setDragging(true)
    setPercent(percentFromClientX(e.clientX))
  }

  function handlePointerMove(e: ReactPointerEvent<HTMLDivElement>) {
    if (!dragging) return
    setPercent(percentFromClientX(e.clientX))
  }

  function handlePointerUp(e: ReactPointerEvent<HTMLDivElement>) {
    e.currentTarget.releasePointerCapture(e.pointerId)
    setDragging(false)
  }

  return (
    <div className="slider-wrap">
      <div
        ref={frameRef}
        className={`slider-frame${compact ? ' slider-frame-compact' : ''}${dragging ? ' slider-frame-dragging' : ''}`}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerCancel={handlePointerUp}
      >
        <img src={beforeUrl} alt={beforeLabel} className="slider-img" crossOrigin="anonymous" draggable={false} />
        <div className="slider-img slider-after" style={{ clipPath: `inset(0 0 0 ${percent}%)` }}>
          <img src={afterUrl} alt={afterLabel} crossOrigin="anonymous" draggable={false} />
        </div>
        <div className="slider-divider" style={{ left: `${percent}%` }}>
          <span className="slider-handle" aria-hidden="true">
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2.4} strokeLinecap="round">
              <path d="M8 6 3 12l5 6M16 6l5 6-5 6" />
            </svg>
          </span>
        </div>
        <span className="slider-tag slider-tag-left">{beforeLabel}</span>
        <span className="slider-tag slider-tag-right">{afterLabel}</span>
      </div>
      <input
        type="range"
        min={0}
        max={100}
        value={percent}
        onChange={(e) => setPercent(Number(e.target.value))}
        className="slider-range"
        aria-label="Comparison slider position"
      />
    </div>
  )
}
