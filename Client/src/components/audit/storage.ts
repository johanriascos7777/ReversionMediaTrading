import { API_URL } from '@/config/env'

export const auditLabels = {
  correcta: 'Correcta',
  observacion: 'Correcta con observación',
  peligrosa: 'Peligrosa',
}
export type AuditStatus = keyof typeof auditLabels
export type Evidence = { id: string; note: string } | { file: File; note: string }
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
  return (await read<{ audit: Audit | null }>(endpoint(key), { signal })).audit
}

export function getAuditStatuses(signal?: AbortSignal) {
  return read<Record<string, AuditStatus>>(base, { signal })
}

export async function saveAudit(audit: Audit) {
  const body = new FormData()
  const images = audit.images.map(image => 'id' in image
    ? { id: image.id, note: image.note } : { note: image.note })
  body.append('audit', JSON.stringify({ ...audit, images }))
  for (const image of audit.images) {
    if ('file' in image) body.append('images', image.file)
  }
  await read(endpoint(audit.key), { method: 'PUT', body })
}
