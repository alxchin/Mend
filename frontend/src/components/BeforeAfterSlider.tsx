import { useState } from 'react'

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

  return (
    <div className="slider-wrap">
      <div className={`slider-frame${compact ? ' slider-frame-compact' : ''}`}>
        <img src={beforeUrl} alt={beforeLabel} className="slider-img" crossOrigin="anonymous" />
        <div className="slider-img slider-after" style={{ clipPath: `inset(0 0 0 ${percent}%)` }}>
          <img src={afterUrl} alt={afterLabel} crossOrigin="anonymous" />
        </div>
        <div className="slider-divider" style={{ left: `${percent}%` }} />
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
