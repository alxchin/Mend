import { useEffect, useRef, useState } from 'react'
import { getHealth } from './api/health'
import { withRetry } from './lib/retry'
import { listAlgorithms } from './api/algorithms'
import { experimentResultDownloadUrl, experimentResultUrl, runExperiment } from './api/experiments'
import { getImage, imageFileUrl, listSampleImages } from './api/images'
import { getAuthToken, setAuthToken } from './api/client'
import * as authApi from './api/auth'
import { ImageUploader } from './components/ImageUploader'
import { AlgorithmForm } from './components/AlgorithmForm'
import { BeforeAfterSlider } from './components/BeforeAfterSlider'
import { MetricsPanel } from './components/MetricsPanel'
import { Histogram } from './components/Histogram'
import { ExperimentList } from './components/ExperimentList'
import { AlgorithmShowcase } from './components/AlgorithmShowcase'
import { AppFeatures } from './components/AppFeatures'
import { Nav } from './components/Nav'
import { Hero } from './components/Hero'
import { HowItWorks } from './components/HowItWorks'
import { SampleDatasets } from './components/SampleDatasets'
import { MetricsShowcase } from './components/MetricsShowcase'
import { FinalCta } from './components/FinalCta'
import { Footer } from './components/Footer'
import { AuthModal } from './components/AuthModal'
import { CloseIcon, DownloadIcon } from './components/icons'
import type { AlgorithmSpec, Experiment, ExperimentRunResponse, ImageOut, UserOut } from './types'
import './App.css'

type BackendStatus = 'checking' | 'ok' | 'unreachable'

function defaultParams(spec: AlgorithmSpec | undefined): Record<string, number> {
  if (!spec) return {}
  return Object.fromEntries(spec.params.map((p) => [p.name, p.default]))
}

function App() {
  const [status, setStatus] = useState<BackendStatus>('checking')
  const [algorithms, setAlgorithms] = useState<AlgorithmSpec[]>([])
  const [algorithmsError, setAlgorithmsError] = useState<string | null>(null)

  const [image, setImage] = useState<ImageOut | null>(null)
  const [referenceImageId, setReferenceImageId] = useState<number | null>(null)
  const [samples, setSamples] = useState<ImageOut[]>([])

  const [selectedAlgorithm, setSelectedAlgorithm] = useState<string>('')
  const [params, setParams] = useState<Record<string, number>>({})

  const [running, setRunning] = useState(false)
  const [runError, setRunError] = useState<string | null>(null)
  const [lastRun, setLastRun] = useState<{ inputImageId: number; response: ExperimentRunResponse } | null>(null)
  const [historyRefreshSignal, setHistoryRefreshSignal] = useState(0)
  const autoRunTriggered = useRef(false)
  // What the landing-page showcase (hero, How it works, Metrics) displays.
  // Deliberately separate from lastRun, which belongs to the playground and is
  // reset whenever the visitor picks a different image -- sharing one state
  // made the landing page go blank the moment someone clicked a sample. Only
  // set once a run has fully completed, so the hero keeps its static preview
  // until the whole two-step demo is done (never a blur-only frame).
  const [showcaseRun, setShowcaseRun] = useState<{ inputImageId: number; response: ExperimentRunResponse } | null>(null)

  const [user, setUser] = useState<UserOut | null>(null)
  const [authModalOpen, setAuthModalOpen] = useState(false)
  const [authModalMode, setAuthModalMode] = useState<'login' | 'signup' | 'reset'>('login')
  const [resetToken, setResetToken] = useState<string | null>(null)
  const [banner, setBanner] = useState<{ kind: 'success' | 'error'; message: string } | null>(null)

  function openAuthModal(mode: 'login' | 'signup' = 'login') {
    setAuthModalMode(mode)
    setAuthModalOpen(true)
  }

  useEffect(() => {
    // Any successful API response proves the server is up, so the other
    // startup calls below also mark it ok -- a browser extension that blocks
    // just this one URL shouldn't leave the badge stuck.
    withRetry(getHealth)
      .then(() => setStatus('ok'))
      .catch(() => setStatus((s) => (s === 'ok' ? s : 'unreachable')))
  }, [])

  useEffect(() => {
    if (!getAuthToken()) return
    authApi
      .getMe()
      .then(setUser)
      .catch(() => {
        // Stored token is stale/expired -- clear it rather than retrying a
        // request that will keep failing on every future page load.
        setAuthToken(null)
        setUser(null)
      })
  }, [])

  // Land on a link from a verification/reset email (?verify_token=... or
  // ?reset_token=...) -- these work whether or not this browser happens to
  // be logged in, since the token itself identifies the account.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const verifyToken = params.get('verify_token')
    const resetTokenParam = params.get('reset_token')

    if (verifyToken) {
      authApi
        .verifyEmail(verifyToken)
        .then((verifiedUser) => {
          setBanner({ kind: 'success', message: 'Your email has been verified.' })
          // Only update local state if this browser is signed in as the
          // account the link just verified -- otherwise leave it alone.
          setUser((prev) => (prev && prev.id === verifiedUser.id ? verifiedUser : prev))
        })
        .catch(() => setBanner({ kind: 'error', message: 'That verification link is invalid or expired.' }))
      params.delete('verify_token')
      window.history.replaceState({}, '', `${window.location.pathname}${params.size ? `?${params}` : ''}`)
    } else if (resetTokenParam) {
      setResetToken(resetTokenParam)
      setAuthModalMode('reset')
      setAuthModalOpen(true)
      params.delete('reset_token')
      window.history.replaceState({}, '', `${window.location.pathname}${params.size ? `?${params}` : ''}`)
    }
  }, [])

  async function handleSignup(email: string, password: string): Promise<UserOut | null> {
    const { token, user: newUser } = await authApi.signup(email, password)
    setAuthToken(token)
    setUser(newUser)
    return newUser
  }

  async function handleLogin(email: string, password: string): Promise<UserOut> {
    const { token, user: loggedInUser } = await authApi.login(email, password)
    setAuthToken(token)
    setUser(loggedInUser)
    return loggedInUser
  }

  async function handleLogout() {
    try {
      await authApi.logout()
    } catch {
      // Even if the request fails (e.g. token already expired), still clear
      // local state so the UI reflects "signed out."
    }
    setAuthToken(null)
    setUser(null)
  }

  useEffect(() => {
    withRetry(listAlgorithms)
      .then((list) => {
        setStatus('ok')
        setAlgorithms(list)
        if (list.length > 0) {
          setSelectedAlgorithm(list[0].name)
          setParams(defaultParams(list[0]))
        }
      })
      .catch((err) => setAlgorithmsError(err instanceof Error ? err.message : 'Failed to load algorithms'))
  }, [])

  useEffect(() => {
    withRetry(listSampleImages)
      .then((list) => {
        setStatus('ok')
        setSamples(list)
        // Let a first-time visitor see the tool working immediately,
        // without requiring an upload first. Prefer chelsea.png for the
        // hero demo -- it has the color/texture to make a blur-then-restore
        // pass dramatically visible, unlike the flatter benchmark images.
        const heroImage = list.find((s) => s.filename === 'chelsea.png') ?? list[0]
        if (heroImage) handleImageReady(heroImage)
      })
      .catch(() => setSamples([]))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  function handleImageReady(nextImage: ImageOut) {
    setImage(nextImage)
    setReferenceImageId(null)
    setLastRun(null)
    setRunError(null)
  }

  function handleSelectAlgorithm(name: string) {
    setSelectedAlgorithm(name)
    setParams(defaultParams(algorithms.find((a) => a.name === name)))
  }

  function handleParamChange(name: string, value: number) {
    setParams((prev) => ({ ...prev, [name]: value }))
  }

  async function handleRun(
    overrideAlgorithm?: string,
    overrideParams?: Record<string, number>,
    overrideImageId?: number,
    overrideReferenceImageId?: number | null,
  ): Promise<ExperimentRunResponse | null> {
    const inputImageId = overrideImageId ?? image?.id
    if (inputImageId == null) return null
    setRunning(true)
    setRunError(null)
    try {
      const response = await runExperiment({
        image_id: inputImageId,
        algorithm: overrideAlgorithm ?? selectedAlgorithm,
        params: overrideParams ?? params,
        reference_image_id: overrideReferenceImageId !== undefined ? overrideReferenceImageId : referenceImageId,
      })
      setLastRun({ inputImageId, response })
      setHistoryRefreshSignal((n) => n + 1)
      if (response.generated_image_id != null) {
        const generated = await getImage(response.generated_image_id)
        setImage(generated)
        setReferenceImageId(response.generated_reference_image_id)
      }
      return response
    } catch (err) {
      setRunError(err instanceof Error ? err.message : 'Run failed')
      return null
    } finally {
      setRunning(false)
    }
  }

  function scrollToStep(id: string) {
    const el = document.getElementById(id)
    if (!el) return
    el.scrollIntoView({ behavior: 'smooth', block: 'center' })
    el.classList.add('panel-pulse')
    window.setTimeout(() => el.classList.remove('panel-pulse'), 1200)
  }

  function handleShowcasePick(name: string) {
    setSelectedAlgorithm(name)
    setParams(defaultParams(algorithms.find((a) => a.name === name)))
    scrollToStep(image ? 'algorithm-step' : 'image-step')
  }

  function handleSamplePick(sample: ImageOut) {
    handleImageReady(sample)
    scrollToStep('image-step')
  }

  function handleHeroFilterPick(name: string) {
    const spec = algorithms.find((a) => a.name === name)
    // Wiener deconvolution only makes sense with the same PSF that actually
    // degraded the image -- reuse runHeroDemo's params rather than the
    // algorithm's generic defaults, which wouldn't match this blur.
    const nextParams =
      name === 'wiener_deconvolve'
        ? { ...defaultParams(spec), sigma: 3.5, psf_size: 21, k: 0.02 }
        : defaultParams(spec)
    setSelectedAlgorithm(name)
    setParams(nextParams)
    const inputImageId = image?.id
    void handleRun(name, nextParams).then((response) => {
      if (response && inputImageId != null) setShowcaseRun({ inputImageId, response })
    })
  }

  // Give the hero's live preview a dramatic, real result to show without the
  // visitor clicking anything: synthetically degrade the auto-loaded sample
  // (real Gaussian blur + noise, not a subtle default) then restore it with
  // Wiener deconvolution, so the before/after is obviously different -- the
  // same simulate_blur -> wiener_deconvolve round trip a user could do by
  // hand, just run automatically once on load.
  useEffect(() => {
    if (autoRunTriggered.current) return
    if (!image || algorithms.length === 0) return
    autoRunTriggered.current = true
    void runHeroDemo(image.id)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [image, algorithms])

  async function runHeroDemo(cleanImageId: number) {
    const blurSpec = algorithms.find((a) => a.name === 'simulate_blur')
    const wienerSpec = algorithms.find((a) => a.name === 'wiener_deconvolve')
    if (!blurSpec || !wienerSpec) return

    const blurParams = { ...defaultParams(blurSpec), sigma: 3.5, psf_size: 21, noise_sigma: 6 }
    const blurResponse = await handleRun('simulate_blur', blurParams, cleanImageId, null)
    if (!blurResponse || blurResponse.generated_image_id == null) return

    const wienerParams = { ...defaultParams(wienerSpec), sigma: 3.5, psf_size: 21, k: 0.02 }
    setSelectedAlgorithm('wiener_deconvolve')
    setParams(wienerParams)
    const restored = await handleRun(
      'wiener_deconvolve',
      wienerParams,
      blurResponse.generated_image_id,
      blurResponse.generated_reference_image_id,
    )
    if (restored) setShowcaseRun({ inputImageId: blurResponse.generated_image_id, response: restored })
  }

  async function handleReloadExperiment(experiment: Experiment) {
    setRunError(null)
    const usedAlgorithm = experiment.steps[0]?.algorithm_name
    if (usedAlgorithm && !algorithms.some((a) => a.name === usedAlgorithm)) {
      setRunError('That experiment used an algorithm that is no longer available, so it can’t be reloaded.')
      return
    }
    try {
      const inputImage = await getImage(experiment.image_id)
      setImage(inputImage)
      setReferenceImageId(experiment.reference_image_id)
      const step = experiment.steps[0]
      if (step) {
        setSelectedAlgorithm(step.algorithm_name)
        setParams(step.params)
      }
      setLastRun({
        inputImageId: experiment.image_id,
        response: { experiment, generated_image_id: null, generated_reference_image_id: null },
      })
    } catch (err) {
      setRunError(err instanceof Error ? err.message : 'Failed to reload experiment')
    }
  }

  return (
    <>
      <Nav user={user} onOpenAuth={() => openAuthModal('login')} onLogout={handleLogout} />
      {banner && (
        <div className={`site-banner site-banner-${banner.kind}`}>
          <span>{banner.message}</span>
          <button type="button" onClick={() => setBanner(null)} aria-label="Dismiss">
            <CloseIcon width={14} height={14} />
          </button>
        </div>
      )}
      {authModalOpen && (
        <AuthModal
          onClose={() => setAuthModalOpen(false)}
          onSignup={handleSignup}
          onLogin={handleLogin}
          initialMode={authModalMode}
          resetToken={resetToken ?? undefined}
        />
      )}
      <Hero
        status={status}
        algorithms={algorithms}
        selectedAlgorithm={selectedAlgorithm}
        lastRun={showcaseRun}
        running={running}
        onFilterPick={handleHeroFilterPick}
      />

      <AppFeatures />

      <HowItWorks samples={samples} algorithms={algorithms} lastRun={showcaseRun} />

      <SampleDatasets samples={samples} onPick={handleSamplePick} />

      <MetricsShowcase lastRun={showcaseRun} />

      <AlgorithmShowcase algorithms={algorithms} onPick={handleShowcasePick} />

      <section className="playground-intro" id="playground">
        <p className="playground-kicker">Try it live</p>
        <h2 className="playground-heading">A real pipeline, not a mockup. Start with the sample below, or upload your own.</h2>
      </section>

      <main className="workspace">
        <ImageUploader onImageReady={handleImageReady} samples={samples} />

        {algorithmsError && <p className="error">{algorithmsError}</p>}

        {image && (
          <>
            <div className="panel">
              <h2>Working image</h2>
              <p className="hint">
                {image.filename} — {image.width}×{image.height}
                {referenceImageId != null && ' — comparing against a known clean reference'}
              </p>
              <img
                className="working-thumb"
                src={imageFileUrl(image.id)}
                alt={image.filename}
                crossOrigin="anonymous"
              />
            </div>

            <AlgorithmForm
              algorithms={algorithms}
              selectedName={selectedAlgorithm}
              params={params}
              running={running}
              disabled={algorithms.length === 0}
              onSelect={handleSelectAlgorithm}
              onParamChange={handleParamChange}
              onRun={() => handleRun()}
            />

            {runError && <p className="error">{runError}</p>}

            {lastRun && (
              <div className="panel">
                <div className="panel-header-row">
                  <h2>
                    <span className="step-badge">3</span> Result
                  </h2>
                  <a
                    className="btn-ghost result-download"
                    href={experimentResultDownloadUrl(lastRun.response.experiment.id)}
                  >
                    <DownloadIcon width={15} height={15} aria-hidden="true" />
                    Download result
                  </a>
                </div>
                <BeforeAfterSlider
                  beforeUrl={imageFileUrl(lastRun.inputImageId)}
                  afterUrl={experimentResultUrl(lastRun.response.experiment.id)}
                />
                <MetricsPanel
                  step={lastRun.response.experiment.steps[0]}
                  hasReference={lastRun.response.experiment.reference_image_id != null}
                />
                <h3>Pixel intensity histogram</h3>
                <Histogram
                  key={lastRun.response.experiment.id}
                  beforeUrl={imageFileUrl(lastRun.inputImageId)}
                  afterUrl={experimentResultUrl(lastRun.response.experiment.id)}
                />
              </div>
            )}
          </>
        )}

        <ExperimentList user={user} refreshSignal={historyRefreshSignal} onReload={handleReloadExperiment} />
      </main>

      <FinalCta />
      <Footer />
    </>
  )
}

export default App
