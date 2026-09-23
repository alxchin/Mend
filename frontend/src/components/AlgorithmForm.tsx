import type { AlgorithmSpec } from '../types'

interface Props {
  algorithms: AlgorithmSpec[]
  selectedName: string
  params: Record<string, number>
  running: boolean
  disabled: boolean
  onSelect: (name: string) => void
  onParamChange: (name: string, value: number) => void
  onRun: () => void
}

export function AlgorithmForm({
  algorithms,
  selectedName,
  params,
  running,
  disabled,
  onSelect,
  onParamChange,
  onRun,
}: Props) {
  const selected = algorithms.find((a) => a.name === selectedName)

  return (
    <div className="panel" id="algorithm-step">
      <h2>
        <span className="step-badge">2</span> Choose an algorithm
      </h2>
      <select
        value={selectedName}
        disabled={disabled || algorithms.length === 0}
        onChange={(e) => onSelect(e.target.value)}
      >
        {algorithms.map((alg) => (
          <option key={alg.name} value={alg.name}>
            {alg.label}
          </option>
        ))}
      </select>

      {selected && (
        <>
          <p className="hint">{selected.description}</p>
          {selected.params.length > 0 && (
            <div className="param-list">
              {selected.params.map((param) => (
                <label key={param.name} className="param-row">
                  <div className="param-label">
                    <span>{param.name}</span>
                    <span className="param-value">{params[param.name] ?? param.default}</span>
                  </div>
                  <input
                    type="range"
                    min={param.min}
                    max={param.max}
                    step={param.type === 'int' ? param.step : (param.max - param.min) / 100}
                    value={params[param.name] ?? param.default}
                    disabled={disabled}
                    onChange={(e) =>
                      onParamChange(
                        param.name,
                        param.type === 'int' ? Math.round(Number(e.target.value)) : Number(e.target.value),
                      )
                    }
                  />
                  <p className="param-help">{param.help}</p>
                </label>
              ))}
            </div>
          )}
        </>
      )}

      <button
        type="button"
        className="btn-primary"
        onClick={onRun}
        disabled={disabled || running || !selected}
      >
        {running && <span className="spinner" aria-hidden="true" />}
        {running ? 'Running…' : 'Run'}
      </button>
    </div>
  )
}
