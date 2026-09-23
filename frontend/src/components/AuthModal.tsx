import { useState } from 'react'
import type { FormEvent } from 'react'
import { CloseIcon } from './icons'
import { requestPasswordReset, resendVerification, resetPassword } from '../api/auth'
import type { UserOut } from '../types'

type Mode = 'login' | 'signup' | 'signup-sent' | 'forgot' | 'forgot-sent' | 'reset'

interface Props {
  onClose: () => void
  onSignup: (email: string, password: string) => Promise<UserOut | null>
  onLogin: (email: string, password: string) => Promise<UserOut>
  initialMode?: Mode
  resetToken?: string
}

function friendlyError(err: unknown): string {
  return err instanceof Error ? err.message.replace(/^(POST|GET) \S+ failed: \d+ /, '') : 'Something went wrong'
}

export function AuthModal({ onClose, onSignup, onLogin, initialMode = 'login', resetToken }: Props) {
  const [mode, setMode] = useState<Mode>(initialMode)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [resendState, setResendState] = useState<'idle' | 'sending' | 'sent'>('idle')

  function switchMode(next: Mode) {
    setMode(next)
    setError(null)
  }

  async function handleLoginOrSignup(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      if (mode === 'signup') {
        await onSignup(email, password)
        setMode('signup-sent')
      } else {
        await onLogin(email, password)
        onClose()
      }
    } catch (err) {
      setError(friendlyError(err))
    } finally {
      setSubmitting(false)
    }
  }

  async function handleForgotSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      await requestPasswordReset(email)
      setMode('forgot-sent')
    } catch (err) {
      setError(friendlyError(err))
    } finally {
      setSubmitting(false)
    }
  }

  async function handleResetSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    if (password !== confirmPassword) {
      setError('Passwords do not match')
      return
    }
    setSubmitting(true)
    try {
      await resetPassword(resetToken ?? '', password)
      switchMode('login')
      setPassword('')
      setConfirmPassword('')
      setError(null)
    } catch (err) {
      setError(friendlyError(err))
    } finally {
      setSubmitting(false)
    }
  }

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
    <div className="auth-modal-overlay" onClick={onClose}>
      <div className="auth-modal panel" onClick={(e) => e.stopPropagation()}>
        <button type="button" className="auth-modal-close" onClick={onClose} aria-label="Close">
          <CloseIcon width={16} height={16} />
        </button>

        {(mode === 'login' || mode === 'signup') && (
          <>
            <div className="auth-modal-tabs">
              <button
                type="button"
                className={mode === 'login' ? 'auth-tab-active' : ''}
                onClick={() => switchMode('login')}
              >
                Sign in
              </button>
              <button
                type="button"
                className={mode === 'signup' ? 'auth-tab-active' : ''}
                onClick={() => switchMode('signup')}
              >
                Create account
              </button>
            </div>

            <form className="auth-form" onSubmit={handleLoginOrSignup}>
              <label className="auth-field">
                <span>Email</span>
                <input
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </label>
              <label className="auth-field">
                <span>Password</span>
                <input
                  type="password"
                  required
                  minLength={8}
                  autoComplete={mode === 'signup' ? 'new-password' : 'current-password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </label>

              {mode === 'login' && (
                <button type="button" className="auth-link" onClick={() => switchMode('forgot')}>
                  Forgot password?
                </button>
              )}

              {error && <p className="error">{error}</p>}

              <button type="submit" className="btn-primary" disabled={submitting}>
                {submitting && <span className="spinner" aria-hidden="true" />}
                {mode === 'signup' ? 'Create account' : 'Sign in'}
              </button>

              <p className="hint auth-hint">
                {mode === 'signup' ? 'Already have an account? ' : "Don't have an account? "}
                <button
                  type="button"
                  className="auth-switch"
                  onClick={() => switchMode(mode === 'signup' ? 'login' : 'signup')}
                >
                  {mode === 'signup' ? 'Sign in' : 'Create one'}
                </button>
              </p>
            </form>
          </>
        )}

        {mode === 'signup-sent' && (
          <div className="auth-notice">
            <h3>Check your email</h3>
            <p className="hint">
              We sent a verification link to <strong>{email}</strong>. Click it to confirm your account.
            </p>
            <button type="button" onClick={handleResend} disabled={resendState !== 'idle'}>
              {resendState === 'sending' && <span className="spinner" aria-hidden="true" />}
              {resendState === 'sent' ? 'Email sent' : resendState === 'sending' ? 'Sending…' : 'Resend email'}
            </button>
            <button type="button" className="btn-primary" onClick={onClose}>
              Done
            </button>
          </div>
        )}

        {mode === 'forgot' && (
          <form className="auth-form" onSubmit={handleForgotSubmit}>
            <h3>Reset your password</h3>
            <label className="auth-field">
              <span>Email</span>
              <input
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </label>

            {error && <p className="error">{error}</p>}

            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting && <span className="spinner" aria-hidden="true" />}
              Send reset link
            </button>
            <button type="button" className="auth-link" onClick={() => switchMode('login')}>
              Back to sign in
            </button>
          </form>
        )}

        {mode === 'forgot-sent' && (
          <div className="auth-notice">
            <h3>Check your email</h3>
            <p className="hint">If an account exists for {email}, we've sent a link to reset your password.</p>
            <button type="button" className="btn-primary" onClick={() => switchMode('login')}>
              Back to sign in
            </button>
          </div>
        )}

        {mode === 'reset' && (
          <form className="auth-form" onSubmit={handleResetSubmit}>
            <h3>Set a new password</h3>
            <label className="auth-field">
              <span>New password</span>
              <input
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </label>
            <label className="auth-field">
              <span>Confirm password</span>
              <input
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
            </label>

            {error && <p className="error">{error}</p>}

            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting && <span className="spinner" aria-hidden="true" />}
              Update password
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
