import { useState } from 'react'
import type { MouseEvent } from 'react'
import { LogoMark, UserIcon } from './icons'
import { resendVerification } from '../api/auth'
import type { UserOut } from '../types'

interface Props {
  user: UserOut | null
  onOpenAuth: () => void
  onLogout: () => void
}

function scrollToTop(e: MouseEvent) {
  e.preventDefault()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

export function Nav({ user, onOpenAuth, onLogout }: Props) {
  const [resendState, setResendState] = useState<'idle' | 'sending' | 'sent'>('idle')

  async function handleResend() {
    setResendState('sending')
    try {
      await resendVerification()
      setResendState('sent')
    } catch {
      setResendState('idle')
    }
  }

  return (
    <div className="nav-wrap">
      <nav className="site-nav" aria-label="Primary">
        <a className="nav-brand" href="#top" onClick={scrollToTop}>
          <span className="nav-mark" aria-hidden="true">
            <LogoMark width={14} height={14} />
          </span>
          <span className="nav-brand-text">
            <span className="nav-name">Mend</span>
            <span className="nav-tagline">See signals. Rebuild reality.</span>
          </span>
        </a>
        <div className="nav-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
          <a href="#datasets">Samples</a>
          <a href="#playground">Playground</a>
        </div>
        <div className="nav-account">
          {user ? (
            <>
              <span className="nav-account-email" title={user.email}>
                <UserIcon width={15} height={15} />
                {user.email}
              </span>
              {!user.email_verified && (
                <button
                  type="button"
                  className="nav-verify-hint"
                  onClick={handleResend}
                  disabled={resendState !== 'idle'}
                  title="Your email address hasn't been verified yet"
                >
                  {resendState === 'sent' ? 'Verification sent' : resendState === 'sending' ? 'Sending…' : 'Verify email'}
                </button>
              )}
              <button type="button" className="nav-signout" onClick={onLogout}>
                Sign out
              </button>
            </>
          ) : (
            <button type="button" className="nav-signin" onClick={onOpenAuth}>
              Sign in
            </button>
          )}
        </div>
        <a className="btn-primary nav-cta" href="#playground">
          Launch Playground →
        </a>
      </nav>
    </div>
  )
}
