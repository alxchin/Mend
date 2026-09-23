import type { CSSProperties } from 'react'

// Decorative only (aria-hidden) — a nod to the FFT magnitude spectrum the
// app itself computes, rather than a generic abstract gradient shape.
const HEIGHTS = [22, 38, 18, 55, 30, 70, 42, 90, 60, 100, 48, 85, 35, 65, 25, 50, 15, 40, 70, 28, 58, 20, 45, 12]

export function SpectrumBars() {
  return (
    <div className="spectrum-bars" aria-hidden="true">
      {HEIGHTS.map((h, i) => (
        <span
          key={i}
          className="spectrum-bar"
          style={{ '--h': `${h}%`, animationDelay: `${i * 0.07}s` } as CSSProperties}
        />
      ))}
    </div>
  )
}
