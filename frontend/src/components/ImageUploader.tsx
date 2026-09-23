import { useEffect, useRef, useState } from 'react'
import { imageFileUrl, listSampleImages, uploadImage } from '../api/images'
import type { ImageOut } from '../types'

interface Props {
  onImageReady: (image: ImageOut) => void
}

export function ImageUploader({ onImageReady }: Props) {
  const [samples, setSamples] = useState<ImageOut[]>([])
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    listSampleImages()
      .then(setSamples)
      .catch(() => setSamples([]))
  }, [])

  async function handleFile(file: File) {
    setUploading(true)
    setError(null)
    try {
      const image = await uploadImage(file)
      onImageReady(image)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setUploading(false)
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  return (
    <div className="panel" id="image-step">
      <h2>
        <span className="step-badge">1</span> Choose an image
      </h2>
      <div className="uploader-row">
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          disabled={uploading}
        >
          {uploading && <span className="spinner" aria-hidden="true" />}
          {uploading ? 'Uploading…' : 'Upload image'}
        </button>
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          hidden
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) void handleFile(file)
          }}
        />
      </div>
      {error && <p className="error">{error}</p>}
      {samples.length > 0 && (
        <>
          <p className="hint">Or pick a sample:</p>
          <div className="sample-grid">
            {samples.map((sample) => (
              <button
                type="button"
                key={sample.id}
                className="sample-thumb"
                onClick={() => onImageReady(sample)}
              >
                <img src={imageFileUrl(sample.id)} alt={sample.filename} />
                <span>{sample.filename}</span>
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
