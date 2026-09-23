import type { MouseEvent } from 'react'
import { LogoMark } from './icons'

function scrollToTop(e: MouseEvent) {
  e.preventDefault()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

export function Nav() {
  return (
    <div className="nav-wrap">
      <nav className="site-nav" aria-label="Primary">
        <a className="nav-brand" href="#top" onClick={scrollToTop}>
          <span className="nav-mark" aria-hidden="true">
            <LogoMark width={14} height={14} />
          </span>
          <span className="nav-name">Mend</span>
        </a>
        <div className="nav-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
          <a href="#datasets">Datasets</a>
          <a href="#playground">Playground</a>
        </div>
        <a className="btn-primary nav-cta" href="#playground">
          Launch Playground →
        </a>
      </nav>
    </div>
  )
}
