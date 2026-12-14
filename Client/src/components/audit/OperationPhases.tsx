import { useEffect, useRef, useState } from 'react'
import { fetchPhases, type PhaseView, type PhasesByModel, type PnlModel } from '@/hooks/useExecution'
import './operation-phases.css'

const cell: React.CSSProperties = { padding: '6px 8px', borderBottom: '1px solid rgba(255,255,255,0.05)', whiteSpace: 'nowrap' }
const head: React.CSSProperties = { ...cell, color: '#6b7280', fontWeight: 600, fontSize: 11, textTransform: 'uppercase', textAlign: 'left' }
const pipFactor = (symbol: string) => (symbol.includes('JPY') ? 100 : 10_000)
const dur = (sec: number) => {
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = sec % 60
  return h ? `${h}h ${m}m` : m ? `${m}m ${s}s` : `${s}s`
}
const usd = (n: number) => `${n > 0 ? '+' : ''}${Math.abs(n) < 0.01 && n !== 0 ? n.toFixed(3) : n.toFixed(2)} USD`
const stamp = (iso: string) =>
  new Date(iso).toLocaleString('es-CO', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' })
const MODELS: { id: PnlModel; label: string }[] = [
  { id: 'capital', label: 'Spread de Capital.com' },
  { id: 'pip1', label: 'Spread de 1 pip' },
]

function PhaseTable({ phases }: { phases: PhaseView[] }) {
  if (phases.length === 0) return <p style={{ margin: 0, color: '#6b7280' }}>Sin datos todavía.</p>
  return (
    <table style={{ borderCollapse: 'collapse', fontSize: 11 }}>
      <thead>
        <tr>
          <th style={head}>#</th>
          <th style={head}>Estado</th>
          <th style={head}>Desde</th>
          <th style={head}>Hasta</th>
          <th style={head}>Duración</th>
          <th style={head}>P&L inicio → último</th>
          <th style={head}>Extremo</th>
        </tr>
      </thead>
      <tbody>
        {phases.map((ph) => (
          <tr key={ph.seq} style={{ color: ph.state === 'green' ? '#34d399' : '#f87171' }}>
            <td style={cell}>{ph.seq}</td>
            <td style={cell}>{ph.state === 'green' ? '🟢 ganancia' : '🔴 holgura'}</td>
            <td style={cell}>{stamp(ph.startedAt)}</td>
            <td style={cell}>{ph.endedAt ? stamp(ph.endedAt) : 'en curso'}</td>
            <td style={cell} title={ph.gapSec ? `Hubo ${dur(ph.gapSec)} sin lecturas` : undefined}>
              {dur(ph.durationSec)}{ph.gapSec ? ' ⚠️' : ''}
            </td>
            <td style={cell}>{usd(ph.startPnl)} → {usd(ph.lastPnl)}</td>
            <td style={cell}>{usd(ph.extremePnl)} · {stamp(ph.extremeAt)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export type PhasePosition = {
  id: number
  symbol: string
  direction: 'BUY' | 'SELL'
  status: string
  openedAt: string
  closedAt: string | null
  trackingSince: string | null
  entrySpread: number | null
  currentSpread: number | null
  brokerGoneAt: string | null
}

export function OperationPhases({ position, onClose }: { position: PhasePosition; onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [data, setData] = useState<PhasesByModel | null>(null)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)
  const { id, status } = position

  useEffect(() => {
    const node = dialog.current!
    node.showModal()
    return () => node.close()
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout>
    async function load() {
      try {
        const phases = await fetchPhases(id, controller.signal)
        if (controller.signal.aborted) return
        setData(phases)
        setError('')
      } catch (err) {
        if (controller.signal.aborted) return
        setError(err instanceof Error ? err.message : String(err))
      }
      if (status !== 'closed') timer = setTimeout(load, 15_000)
    }
    void load()
    return () => {
      controller.abort()
      clearTimeout(timer)
    }
  }, [id, status, attempt])

  const late = position.trackingSince && Date.parse(position.trackingSince) - Date.parse(position.openedAt) > 120_000
  const spread = (value: number) => (value * pipFactor(position.symbol)).toFixed(1)
  return (
    <dialog ref={dialog} className="operation-phases" aria-labelledby="phase-heading"
      onCancel={event => { event.preventDefault(); onClose() }}>
      <header>
        <h2 id="phase-heading">Fases de la operación #{id} · {position.symbol} · {position.direction}</h2>
        <button type="button" onClick={onClose}>Cerrar detalle</button>
      </header>
      <p>
        Apertura {stamp(position.openedAt)}
        {position.trackingSince && ` · medida desde ${stamp(position.trackingSince)}`}
        {position.entrySpread != null && ` · spread de entrada ${spread(position.entrySpread)} pips`}
        {position.currentSpread != null && ` · spread actual ${spread(position.currentSpread)} pips`}
        {position.closedAt && ` · cierre ${stamp(position.closedAt)}`}
      </p>
      {late && <p>⚠️ La medición empezó después de la apertura. El tramo anterior quedó sin registrar.</p>}
      {position.brokerGoneAt && <p>⚠️ El broker dejó de mostrarla abierta el {stamp(position.brokerGoneAt)}.</p>}
      {error && <p role="alert">No se pudieron cargar las fases ({error}). <button type="button" onClick={() => { setError(''); setAttempt(n => n + 1) }}>Reintentar</button></p>}
      {!data && !error && <p role="status">Cargando fases…</p>}
      {data && <div className="phase-models">
        {MODELS.map(({ id: model, label }) => {
          const phases = data[model]
          const green = phases.filter(ph => ph.state === 'green').length
          return (
            <section key={model}>
              <h3>{label} · <span title="Tramos en holgura y en ganancia">🔴×{phases.length - green} 🟢×{green}</span></h3>
              <div className="phase-scroll"><PhaseTable phases={phases} /></div>
            </section>
          )
        })}
      </div>}
    </dialog>
  )
}
