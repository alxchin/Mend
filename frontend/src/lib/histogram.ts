export interface HistogramStats {
  bins: number[]
  min: number
  max: number
  mean: number
  std: number
}

const BIN_COUNT = 64
const BIN_WIDTH = 256 / BIN_COUNT

function computeStats(pixels: Uint8ClampedArray): HistogramStats {
  const bins = new Array<number>(BIN_COUNT).fill(0)
  let sum = 0
  let sumSq = 0
  let min = 255
  let max = 0
  let n = 0

  for (let i = 0; i < pixels.length; i += 4) {
    const lum = 0.299 * pixels[i] + 0.587 * pixels[i + 1] + 0.114 * pixels[i + 2]
    const rounded = Math.round(lum)
    bins[Math.min(BIN_COUNT - 1, Math.floor(lum / BIN_WIDTH))]++
    sum += lum
    sumSq += lum * lum
    if (rounded < min) min = rounded
    if (rounded > max) max = rounded
    n++
  }

  const mean = n === 0 ? 0 : sum / n
  const variance = n === 0 ? 0 : Math.max(sumSq / n - mean * mean, 0)
  return { bins, min, max, mean, std: Math.sqrt(variance) }
}

export function binRange(index: number): [number, number] {
  const lo = Math.round(index * BIN_WIDTH)
  const hi = Math.round((index + 1) * BIN_WIDTH) - 1
  return [lo, hi]
}

export { BIN_COUNT }

export async function loadHistogramStats(url: string): Promise<HistogramStats> {
  const img = new Image()
  img.crossOrigin = 'anonymous'
  await new Promise<void>((resolve, reject) => {
    img.onload = () => resolve()
    img.onerror = () => reject(new Error('Failed to load image for histogram'))
    img.src = url
  })

  const canvas = document.createElement('canvas')
  canvas.width = img.naturalWidth
  canvas.height = img.naturalHeight
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D context unavailable')
  ctx.drawImage(img, 0, 0)

  const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height)
  return computeStats(data)
}
