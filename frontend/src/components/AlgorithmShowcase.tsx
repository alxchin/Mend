import type { AlgorithmSpec } from '../types'
import { ALGORITHM_ICONS } from './algorithmIcons'
import { WienerIcon } from './icons'

interface Props {
  algorithms: AlgorithmSpec[]
  onPick: (name: string) => void
}

export function AlgorithmShowcase({ algorithms, onPick }: Props) {
  if (algorithms.length === 0) return null

  return (
    <section className="showcase" id="algorithms" aria-label="The algorithms Mend implements">
      <p className="showcase-kicker">Six algorithms. Each one implemented from the math up.</p>
      <div className="showcase-grid">
        {algorithms.map((alg, i) => {
          const Icon = ALGORITHM_ICONS[alg.name] ?? WienerIcon
          return (
            <button
              type="button"
              key={alg.name}
              className="showcase-card"
              style={{ animationDelay: `${0.06 * i}s` }}
              onClick={() => onPick(alg.name)}
            >
              <span className="showcase-icon">
                <Icon />
              </span>
              <span className="showcase-label">{alg.label}</span>
              <span className="showcase-desc">{alg.description}</span>
            </button>
          )
        })}
      </div>
    </section>
  )
}
