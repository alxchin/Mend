import { useState } from 'react'
import type { FormEvent } from 'react'
import { CloseIcon } from './icons'
import type { UserOut } from '../types'

interface Props {
  onClose: () => void
  onSignup: (email: string, password: string) => Promise<UserOut>
  onLogin: (email: string, password: string) => Promise<UserOut>
}

export function AuthModal({ onClose, onSignup, onLogin }: Props) {
  const [mode, setMode] = useState<'login' | 'signup'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      if (mode === 'signup') {
        await onSignup(email, password)
      } else {
        await onLogin(email, password)
      }
      onClose()
    } catch (err) {
      setError(err instanceof Error ? err.message.replace(/^POST \S+ failed: \d+ /, '') : 'Something went wrong')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="auth-modal-overlay" onClick={onClose}>
      <div className="auth-modal panel" onClick={(e) => e.stopPropagation()}>
        <button type="button" className="auth-modal-close" onClick={onClose} aria-label="Close">
          <CloseIcon width={16} height={16} />
        </button>

        <div className="auth-modal-tabs">
          <button
            type="button"
            className={mode === 'login' ? 'auth-tab-active' : ''}
            onClick={() => {
              setMode('login')
              setError(null)
            }}
          >
            Sign in
          </button>
          <button
            type="button"
            className={mode === 'signup' ? 'auth-tab-active' : ''}
            onClick={() => {
              setMode('signup')
              setError(null)
            }}
          >
            Create account
          </button>
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>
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
              onClick={() => {
                setMode(mode === 'signup' ? 'login' : 'signup')
                setError(null)
              }}
            >
              {mode === 'signup' ? 'Sign in' : 'Create one'}
            </button>
          </p>
        </form>
      </div>
    </div>
  )
}
