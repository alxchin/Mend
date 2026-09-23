import { SpectrumBars } from './SpectrumBars'

// Decorative hero panel — an abstraction of the FFT/reconstruction pipeline,
// not a claimed result. Real before/after comparisons only ever come from
// the live playground below, using the visitor's own image.
export function HeroVisual() {
  return (
    <div className="hero-visual" aria-hidden="true">
      <div className="hero-visual-grid" />
      <div className="hero-visual-card">
        <p className="hero-visual-label">frequency domain</p>
        <div className="hero-visual-ring" />
        <SpectrumBars />
        <p className="hero-visual-caption">Same data. A clearer story.</p>
      </div>
      <div className="hero-chip hero-chip-a">
        <span>PSNR, example run</span>
        <strong>+8.6 dB</strong>
      </div>
      <div className="hero-chip hero-chip-b">
        <span>SSIM, example run</span>
        <strong>0.94</strong>
      </div>
    </div>
  )
}
