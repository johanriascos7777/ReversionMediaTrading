import { useEffect, useRef, useState } from 'react'
import { auditLabels, getAudit, saveAudit } from './storage'
import type { AuditStatus } from './storage'
import './audit.css'

export function AuditEditor({ auditKey, title, onClose, onSaved }: {
  auditKey: string
  title: string
  onClose: () => void
  onSaved: (status: AuditStatus) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [status, setStatus] = useState<AuditStatus | ''>('')
  const [observations, setObservations] = useState('')
  const [image, setImage] = useState<Blob | null>(null)
  const preview = useRef<HTMLImageElement>(null)
  const [imageNote, setImageNote] = useState('')
  const [showNote, setShowNote] = useState(false)
  const [ready, setReady] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const node = dialog.current!
    node.showModal()
    let active = true
    getAudit(auditKey).then(audit => {
      if (!active) return
      if (audit) {
        setStatus(audit.status)
        setObservations(audit.observations)
        setImage(audit.image)
        setImageNote(audit.imageNote)
        setShowNote(Boolean(audit.imageNote))
      }
      setReady(true)
    }).catch(() => { if (active) setError('No se pudo abrir la auditoría en este navegador.') })
    return () => { active = false; node.close() }
  }, [auditKey])

  useEffect(() => {
    if (!image || !preview.current) return
    const url = URL.createObjectURL(image)
    preview.current.src = url
    return () => URL.revokeObjectURL(url)
  }, [image])

  function attach(file: File) {
    if (!file.type.startsWith('image/')) {
      setError('Selecciona un archivo de imagen.')
      return
    }
    setImage(file)
    setImageNote('')
    setShowNote(false)
    setError('')
  }

  async function submit() {
    if (!status || !ready || saving) return
    setSaving(true)
    try {
      await saveAudit({ key: auditKey, status, observations, image, imageNote })
      onSaved(status)
    } catch {
      setError('No se pudo guardar. Revisa el espacio disponible y vuelve a intentarlo.')
      setSaving(false)
    }
  }

  return <dialog ref={dialog} className="audit-editor" aria-labelledby="audit-heading"
    onCancel={event => { event.preventDefault(); if (!saving) onClose() }}
    onPaste={event => {
      const file = Array.from(event.clipboardData.files).find(item => item.type.startsWith('image/'))
      if (file && ready && !saving) { event.preventDefault(); attach(file) }
    }}>
    <h2 id="audit-heading">Auditar {title}</h2>
    <form onSubmit={event => { event.preventDefault(); void submit() }}>
      <fieldset disabled={!ready || saving}>
        <label>Estado
          <select required value={status} onChange={e => setStatus(e.target.value as AuditStatus)}>
            <option value="" disabled>Selecciona un estado</option>
            {Object.entries(auditLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select>
        </label>
        <label>Observaciones de la auditoría
          <textarea rows={2} value={observations} onChange={e => setObservations(e.target.value)} />
        </label>
        <div className="audit-evidence">
          <label>Captura del gráfico <small>Pega una imagen aquí o selecciónala de tus archivos.</small>
            <input type="file" accept="image/*" onChange={e => {
              const file = e.target.files?.[0]
              if (file) attach(file)
              e.target.value = ''
            }} />
          </label>
          {image && <>
            <img ref={preview} alt="Captura del gráfico para esta auditoría" />
            <div className="audit-actions">
              {!showNote && <button type="button" onClick={() => setShowNote(true)}>＋ Nota de la imagen</button>}
              <button type="button" onClick={() => { setImage(null); setImageNote(''); setShowNote(false) }}>Quitar imagen</button>
            </div>
            {showNote && <label>Nota de la imagen<textarea autoFocus rows={2} value={imageNote} onChange={e => setImageNote(e.target.value)} /></label>}
          </>}
        </div>
      </fieldset>
      {error && <p role="alert">{error}</p>}
      <footer>
        <small>Guardado en este navegador</small>
        <button type="button" disabled={saving} onClick={onClose}>Cancelar</button>
        <button className="audit-save" disabled={!ready || saving}>{saving ? 'Guardando…' : 'Guardar'}</button>
      </footer>
    </form>
  </dialog>
}
