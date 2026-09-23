import { LogoMark } from './icons'

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-brand">
        <span className="nav-mark" aria-hidden="true">
          <LogoMark width={14} height={14} />
        </span>
        <span>Mend</span>
      </div>
      <nav className="footer-links" aria-label="Footer">
        <a href="https://github.com/alxchin/Mend#readme" target="_blank" rel="noreferrer">
          About
        </a>
        <a href="#features">Algorithms</a>
        <a href="#datasets">Datasets</a>
        <a href="#playground">Playground</a>
        <a href="https://github.com/alxchin/Mend" target="_blank" rel="noreferrer">
          GitHub
        </a>
      </nav>
      <p className="footer-note">Built for curious minds exploring image processing.</p>
    </footer>
  )
}
