import { InspectIcon, TuneIcon, UploadIcon } from './icons'

const STEPS = [
  {
    icon: UploadIcon,
    title: 'Choose an image',
    body: 'Upload your own, or start from a sample — a classic benchmark image or a real microscopy slide.',
  },
  {
    icon: TuneIcon,
    title: 'Tune the algorithm',
    body: 'Pick from six algorithms and adjust their parameters — sigma, kernel size, tile size — and see the result change live.',
  },
  {
    icon: InspectIcon,
    title: 'Inspect the result',
    body: 'Compare before/after, read the pixel histogram, and check PSNR/SSIM/MSE whenever a known-clean reference exists.',
  },
]

export function HowItWorks() {
  return (
    <section className="how-it-works" id="how-it-works" aria-label="How Mend works">
      <p className="section-kicker">How it works</p>
      <h2 className="section-heading">From image to insight in three steps.</h2>
      <div className="how-it-works-grid">
        {STEPS.map((step, i) => (
          <div className="how-step" key={step.title} style={{ animationDelay: `${0.08 * i}s` }}>
            <span className="how-step-number">{i + 1}</span>
            <span className="how-step-icon">
              <step.icon />
            </span>
            <h3>{step.title}</h3>
            <p>{step.body}</p>
            {i < STEPS.length - 1 && (
              <span className="how-step-arrow" aria-hidden="true">
                →
              </span>
            )}
          </div>
        ))}
      </div>
    </section>
  )
}
