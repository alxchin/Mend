import { imageFileUrl } from '../api/images'
import type { ImageOut } from '../types'

interface Meta {
  category: string
  description: string
}

// Honest, filename-keyed metadata for the four offline scikit-image samples
// this app actually ships (see backend/app/seed.py) — no invented ultrasound
// or x-ray categories the app doesn't have real images for.
const SAMPLE_META: Record<string, Meta> = {
  'cameraman.png': {
    category: 'Benchmark',
    description: 'The classic image-processing test image, used throughout this project itself.',
  },
  'astronaut.png': {
    category: 'Portrait',
    description: 'A color image for testing algorithms that need to preserve natural detail.',
  },
  'coins.png': {
    category: 'Benchmark',
    description: 'A grayscale scan — a solid test case for denoising and thresholding.',
  },
  'immunohistochemistry.png': {
    category: 'Microscopy',
    description: 'A real stained-tissue micrograph — fine structure for denoising and sharpening.',
  },
}

interface Props {
  samples: ImageOut[]
  onPick: (image: ImageOut) => void
}

export function SampleDatasets({ samples, onPick }: Props) {
  if (samples.length === 0) return null

  return (
    <section className="datasets" id="datasets" aria-label="Sample images">
      <p className="section-kicker">Sample images</p>
      <h2 className="section-heading">Real images. Real possibilities.</h2>
      <div className="datasets-grid">
        {samples.map((sample, i) => {
          const meta = SAMPLE_META[sample.filename] ?? { category: 'Sample', description: sample.filename }
          return (
            <button
              type="button"
              key={sample.id}
              className="dataset-card"
              style={{ animationDelay: `${0.06 * i}s` }}
              onClick={() => onPick(sample)}
            >
              <img src={imageFileUrl(sample.id)} alt={sample.filename} crossOrigin="anonymous" />
              <span className="dataset-category">{meta.category}</span>
              <span className="dataset-desc">{meta.description}</span>
            </button>
          )
        })}
      </div>
    </section>
  )
}
