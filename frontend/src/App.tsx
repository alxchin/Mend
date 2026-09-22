import { useEffect, useState } from 'react'
import { getHealth } from './api/health'
import './App.css'

type BackendStatus = 'checking' | 'ok' | 'unreachable'

function App() {
  const [status, setStatus] = useState<BackendStatus>('checking')

  useEffect(() => {
    getHealth()
      .then(() => setStatus('ok'))
      .catch(() => setStatus('unreachable'))
  }, [])

  return (
    <section id="center">
      <h1>Mend</h1>
      <p>Interactive image processing & reconstruction lab.</p>
      <p>
        Backend:{' '}
        <strong data-status={status}>
          {status === 'checking' && 'checking...'}
          {status === 'ok' && 'connected'}
          {status === 'unreachable' && 'unreachable'}
        </strong>
      </p>
    </section>
  )
}

export default App
