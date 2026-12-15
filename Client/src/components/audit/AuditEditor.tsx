import { useEffect, useRef, useState } from 'react'
import { auditLabels, getAudit, imageUrl, saveAudit } from './storage'
import type { AuditStatus, Evidence } from './storage'
import './audit.css'

const MAX_IMAGES = 8
const allowed = ['image/png', 'image/jpeg', 'image/webp']

function Capture({ auditKey, image, index, onRemove, onNote }: {
  auditKey: string
  image: Evidence
  index: number
  onRemove: () => void
  onNote: (value: string) => void
}) {
  const [showNote, setShowNote] = useState(Boolean(image.note))
  const [failed, setFailed] = useState(false)
  const link = useRef<HTMLAnchorElement>(null)
  const preview = useRef<HTMLImageElement>(null)
  const file = 'file' in image ? image.file : undefined

  useEffect(() => {
    if (!file || !preview.current || !link.current) return
    const local = URL.createObjectURL(file)
    link.current.href = local
    preview.current.src = local
    return () => URL.revokeObjectURL(local)
  }, [file])

  return <div className="audit-capture">
    <a ref={link} href={'id' in image ? imageUrl(auditKey, image.id, 'full') : undefined}
      target="_blank" rel="noopener noreferrer" title="Abrir a tamaño completo">
      <img ref={preview} src={'id' in image ? imageUrl(auditKey, image.id, 'thumb') : undefined}
        alt={`Captura ${index + 1} · Abrir a tamaño completo`} onError={() => setFailed(true)} />
    </a>
    {failed && <small role="alert">La vista previa no está disponible. La referencia sigue guardada.</small>}
    <div className="audit-actions">
      {!showNote && <button type="button" onClick={() => setShowNote(true)}>＋ Nota de la imagen</button>}
      <button type="button" onClick={onRemove}>Quitar imagen</button>
    </div>
    {showNote && <label>Nota de la imagen {index + 1}<textarea rows={2} maxLength={5000}
      value={image.note} onChange={event => onNote(event.target.value)} /></label>}
  </div>
}

export function AuditEditor({ auditKey, title, onClose, onSaved }: {
  auditKey: string
  title: string
  onClose: () => void
  onSaved: (status: AuditStatus) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [status, setStatus] = useState<AuditStatus | ''>('')
  const [observations, setObservations] = useState('')
  const [images, setImages] = useState<Evidence[]>([])
  const [revision, setRevision] = useState<number | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const node = dialog.current!
    const request = new AbortController()
    node.showModal()
    getAudit(auditKey, request.signal).then(audit => {
      if (request.signal.aborted) return
      if (audit) {
        setStatus(audit.status)
        setObservations(audit.observations)
        setImages(audit.images)
      }
      setRevision(audit?.revision ?? 0)
    }).catch(() => {
      if (!request.signal.aborted) setError('No se pudo abrir la auditoría. Verifica el servidor local.')
    })
    return () => { request.abort(); node.close() }
  }, [auditKey])

  function attach(files: File[]) {
    if (!files.length) return
    if (files.length + images.length > MAX_IMAGES) return setError('Puedes guardar hasta 8 capturas por auditoría.')
    if (files.some(file => !allowed.includes(file.type) || !file.size || file.size > 10 * 1024 * 1024)) {
      return setError('Selecciona archivos PNG, JPEG o WebP de hasta 10 MB cada uno.')
    }
    setImages([...images, ...files.map(file => ({ file, note: '' }))])
    setError('')
  }

  async function submit() {
    if (!status || revision === null || saving) return
    setSaving(true)
    setError('')
    try {
      await saveAudit({ key: auditKey, status, observations, images, revision })
      onSaved(status)
    } catch (err) {
      setError(err instanceof Error && !(err instanceof TypeError) ? err.message
        : 'No se pudo guardar. Revisa la conexión y vuelve a intentarlo.')
      setSaving(false)
    }
  }

  return <dialog ref={dialog} className="audit-editor" aria-labelledby="audit-heading"
    onCancel={event => { event.preventDefault(); if (!saving) onClose() }}
    onPaste={event => {
      const files = Array.from(event.clipboardData.files)
      if (files.length && revision !== null && !saving) { event.preventDefault(); attach(files) }
    }}>
    <h2 id="audit-heading">Auditar {title}</h2>
    <form onSubmit={event => { event.preventDefault(); void submit() }}>
      <fieldset disabled={revision === null || saving}>
        <label>Estado
          <select required value={status} onChange={e => setStatus(e.target.value as AuditStatus)}>
            <option value="" disabled>Selecciona un estado</option>
            {Object.entries(auditLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select>
        </label>
        <label>Observaciones de la auditoría
          <textarea rows={2} maxLength={10000} value={observations} onChange={e => setObservations(e.target.value)} />
        </label>
        <div className="audit-evidence">
          <label>Capturas del gráfico · {images.length}/{MAX_IMAGES}
            <small>Pega o selecciona imágenes PNG, JPEG o WebP. Máximo 10 MB por archivo.</small>
            <input type="file" multiple accept={allowed.join(',')} disabled={images.length >= MAX_IMAGES} onChange={e => {
              attach(Array.from(e.target.files ?? []))
              e.target.value = ''
            }} />
          </label>
          {images.map((image, index) => <Capture
            key={'id' in image ? image.id : [image.file.name, image.file.size, image.file.lastModified, index].join('-')}
            auditKey={auditKey} image={image} index={index}
            onRemove={() => { setImages(images.filter((_, i) => i !== index)); setError('') }}
            onNote={note => setImages(images.map((entry, i) => i === index ? { ...entry, note } : entry))} />)}
        </div>
      </fieldset>
      {error && <p role="alert">{error}</p>}
      <footer>
        <small>{saving ? 'Guardando…' : 'MySQL · Imágenes locales'}</small>
        <button type="button" disabled={saving} onClick={onClose}>Cancelar</button>
        <button className="audit-save" disabled={saving || revision === null}>{saving ? 'Guardando…' : 'Guardar'}</button>
      </footer>
    </form>
  </dialog>
}
