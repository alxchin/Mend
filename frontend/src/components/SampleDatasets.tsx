import { imageFileUrl } from '../api/images'
import type { ImageOut } from '../types'

// Honest, filename-keyed labels for the offline scikit-image samples this
// app actually ships (see backend/app/seed.py) — no invented ultrasound or
// x-ray categories the app doesn't have real images for.
const SAMPLE_CATEGORY: Record<string, string> = {
  'chelsea.png': 'Wildlife',
  'cameraman.png': 'Benchmark',
  'astronaut.png': 'Portrait',
  'coins.png': 'Benchmark',
  'immunohistochemistry.png': 'Microscopy',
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
          const category = SAMPLE_CATEGORY[sample.filename] ?? 'Sample'
          return (
            <button
              type="button"
              key={sample.id}
              className="dataset-card"
              style={{ animationDelay: `${0.06 * i}s` }}
              onClick={() => onPick(sample)}
            >
              <img
                src={imageFileUrl(sample.id)}
                alt={`${category} sample image for image processing demo — ${sample.filename}`}
                crossOrigin="anonymous"
              />
              <span className="dataset-category">{category}</span>
            </button>
          )
        })}
      </div>
    </section>
  )
}
