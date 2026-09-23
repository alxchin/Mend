import { useEffect, useRef, useState } from 'react'
import { getHealth } from './api/health'
import { listAlgorithms } from './api/algorithms'
import { experimentResultUrl, runExperiment } from './api/experiments'
import { getImage, imageFileUrl, listSampleImages } from './api/images'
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
import type { AlgorithmSpec, Experiment, ExperimentRunResponse, ImageOut } from './types'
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

  useEffect(() => {
    getHealth()
      .then(() => setStatus('ok'))
      .catch(() => setStatus('unreachable'))
  }, [])

  useEffect(() => {
    listAlgorithms()
      .then((list) => {
        setAlgorithms(list)
        if (list.length > 0) {
          setSelectedAlgorithm(list[0].name)
          setParams(defaultParams(list[0]))
        }
      })
      .catch((err) => setAlgorithmsError(err instanceof Error ? err.message : 'Failed to load algorithms'))
  }, [])

  useEffect(() => {
    listSampleImages()
      .then((list) => {
        setSamples(list)
        // Let a first-time visitor see the tool working immediately,
        // without requiring an upload first.
        if (list.length > 0) handleImageReady(list[0])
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

  async function handleRun(overrideAlgorithm?: string, overrideParams?: Record<string, number>) {
    if (!image) return
    setRunning(true)
    setRunError(null)
    const inputImageId = image.id
    try {
      const response = await runExperiment({
        image_id: inputImageId,
        algorithm: overrideAlgorithm ?? selectedAlgorithm,
        params: overrideParams ?? params,
        reference_image_id: referenceImageId,
      })
      setLastRun({ inputImageId, response })
      setHistoryRefreshSignal((n) => n + 1)
      if (response.generated_image_id != null) {
        const generated = await getImage(response.generated_image_id)
        setImage(generated)
        setReferenceImageId(response.generated_reference_image_id)
      }
    } catch (err) {
      setRunError(err instanceof Error ? err.message : 'Run failed')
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
    const nextParams = defaultParams(spec)
    setSelectedAlgorithm(name)
    setParams(nextParams)
    void handleRun(name, nextParams)
  }

  // Give the hero's live preview a real result to show without the visitor
  // clicking anything: once the auto-loaded sample and the algorithm list
  // have both arrived, run the default algorithm against it exactly once.
  useEffect(() => {
    if (autoRunTriggered.current) return
    if (!image || algorithms.length === 0 || !selectedAlgorithm) return
    autoRunTriggered.current = true
    void handleRun()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [image, algorithms, selectedAlgorithm])

  async function handleReloadExperiment(experiment: Experiment) {
    setRunError(null)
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
      <Nav />
      <Hero
        status={status}
        algorithms={algorithms}
        selectedAlgorithm={selectedAlgorithm}
        image={image}
        lastRun={lastRun}
        running={running}
        onFilterPick={handleHeroFilterPick}
      />

      <AppFeatures />

      <HowItWorks />

      <SampleDatasets samples={samples} onPick={handleSamplePick} />

      <MetricsShowcase />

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
                <h2>
                  <span className="step-badge">3</span> Result
                </h2>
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

        <ExperimentList refreshSignal={historyRefreshSignal} onReload={handleReloadExperiment} />
      </main>

      <FinalCta />
      <Footer />
    </>
  )
}

export default App
