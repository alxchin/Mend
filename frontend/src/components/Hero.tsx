import { HeroVisual } from './HeroVisual'

type BackendStatus = 'checking' | 'ok' | 'unreachable'

interface Props {
  status: BackendStatus
}

export function Hero({ status }: Props) {
  return (
    <header className="hero" id="top">
      <div className="hero-copy">
        <p className="hero-kicker">
          <span className="status-dot" data-status={status} aria-hidden="true" />
          {status === 'checking' && 'Connecting to backend…'}
          {status === 'ok' && 'An interactive image-processing lab'}
          {status === 'unreachable' && 'Backend unreachable — start the API to continue'}
        </p>
        <h1>
          Learn image processing
          <br />
          by <span className="hero-highlight">seeing it happen.</span>
        </h1>
        <p className="hero-sub">
          Explore denoising, sharpening, contrast enhancement, FFT analysis, and Wiener
          deconvolution — implemented from the math up, with PSNR/SSIM/MSE to prove a
          reconstruction actually helped.
        </p>
        <div className="hero-ctas">
          <a className="btn-primary" href="#playground">
            Launch Playground →
          </a>
          <a className="btn-ghost" href="#features">
            Explore algorithms
          </a>
        </div>
        <ul className="hero-trust">
          <li>No installation. Just your browser.</li>
          <li>Real algorithms, real results.</li>
          <li>Built for learners and curious minds.</li>
        </ul>
      </div>
      <HeroVisual />
    </header>
  )
}
