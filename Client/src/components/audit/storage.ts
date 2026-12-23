import { API_URL } from '@/config/env'

export const auditLabels = {
  correcta: 'Correcta',
  observacion: 'Correcta con observación',
  peligrosa: 'Peligrosa',
  no_aprobado: 'No aprobado',
}
export type AuditStatus = keyof typeof auditLabels
export const replyLabels = {
  respuesta: 'Respuesta',
  consejo: 'Consejo',
  recomendacion: 'Recomendación',
  propuesta: 'Propuesta',
}
export type AuditReplyItem = { kind: keyof typeof replyLabels; text: string }
type AuditReply = { version: number; items: AuditReplyItem[] }
export const timeframes = ['15m', '5m', '1m'] as const
export type CaptureDetails = { note: string; timeframe: typeof timeframes[number] | null }
export type Evidence = CaptureDetails & ({ id: string } | { file: File })
export type Audit = {
  key: string
  status: AuditStatus
  observations: string
  revision: number
  images: Evidence[]
}

const base = API_URL + '/audits'
const endpoint = (key: string) => base + '/' + encodeURIComponent(key)

export function imageUrl(key: string, id: string, variant: 'thumb' | 'full') {
  return endpoint(key) + '/images/' + encodeURIComponent(id) + '/' + variant
}

async function read<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init)
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(response.status === 413 ? 'La imagen supera el límite de 10 MB.'
      : response.status < 500 && typeof body?.message === 'string' ? body.message
      : 'No se pudo acceder al archivo de auditorías. Revisa la conexión con el servidor local.')
  }
  return response.json()
}

export async function getAudit(key: string, signal?: AbortSignal) {
  type SavedAudit = Audit & { reply: AuditReply | null }
  return (await read<{ audit: SavedAudit | null }>(endpoint(key), { signal })).audit
}

export function getAuditStatuses(signal?: AbortSignal) {
  return read<Record<string, AuditStatus>>(base, { signal })
}

export async function saveAudit(audit: Audit) {
  const body = new FormData()
  const images = audit.images.map(image => ({
    id: 'id' in image ? image.id : undefined,
    note: image.note,
    timeframe: image.timeframe,
  }))
  body.append('audit', JSON.stringify({ ...audit, images }))
  for (const image of audit.images) {
    if ('file' in image) body.append('images', image.file)
  }
  await read(endpoint(audit.key), { method: 'PUT', body })
}
