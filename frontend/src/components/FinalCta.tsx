import { SpectrumBars } from './SpectrumBars'

export function FinalCta() {
  return (
    <section className="final-cta">
      <SpectrumBars />
      <h2>Ready to make images clearer?</h2>
      <p className="final-cta-desc">Explore image processing through experimentation instead of equations alone.</p>
      <a className="btn-primary" href="#playground">
        Launch Playground →
      </a>
      <p className="final-cta-note">No signup required. Just curiosity.</p>
    </section>
  )
}
