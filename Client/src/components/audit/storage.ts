import { API_URL } from '@/config/env'

export const auditLabels = {
  correcta: 'Correcta',
  observacion: 'Correcta con observación',
  peligrosa: 'Peligrosa',
}
export type AuditStatus = keyof typeof auditLabels
export type Audit = {
  key: string
  status: AuditStatus
  observations: string
  image: Blob | null
  imageNote: string
}

async function openAudits() {
  return new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open(`operation-audits:${API_URL}`, 1)
    request.onupgradeneeded = () => {
      request.result.createObjectStore('audits', { keyPath: 'key' }).createIndex('status', 'status')
    }
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error)
  })
}

export async function getAudit(key: string): Promise<Audit | undefined> {
  const db = await openAudits()
  try {
    return await new Promise<Audit | undefined>((resolve, reject) => {
      const request = db.transaction('audits').objectStore('audits').get(key)
      request.onsuccess = () => resolve(request.result)
      request.onerror = () => reject(request.error)
    })
  } finally { db.close() }
}

export async function getAuditStatuses() {
  const db = await openAudits()
  try {
    return await new Promise<Record<string, AuditStatus>>((resolve, reject) => {
      const statuses: Record<string, AuditStatus> = {}
      const request = db.transaction('audits').objectStore('audits').index('status').openKeyCursor()
      request.onerror = () => reject(request.error)
      request.onsuccess = () => {
        const cursor = request.result
        if (!cursor) return resolve(statuses)
        statuses[String(cursor.primaryKey)] = cursor.key as AuditStatus
        cursor.continue()
      }
    })
  } finally { db.close() }
}

export async function saveAudit(audit: Audit) {
  const db = await openAudits()
  try {
    await new Promise<void>((resolve, reject) => {
      const transaction = db.transaction('audits', 'readwrite')
      transaction.oncomplete = () => resolve()
      transaction.onabort = () => reject(transaction.error)
      transaction.objectStore('audits').put(audit)
    })
  } finally { db.close() }
}
