// Node >= 20. No importa el servidor. Una lectura consistente y un CSV local.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {createRequire} = require('node:module')
const crypto = require('node:crypto')
const root = path.resolve(__dirname, '../../../..')
const server = path.join(root, 'NestServer')
const load = createRequire(path.join(server,'package.json'))
const d = load('dotenv').parse(fs.readFileSync(path.join(server, '.env')))
const iso = t => t ? t.toISOString() : null
const sec = (a,b) => !a || !b ? null : (b-a)/1000
const num = x => x==null ? null : Number(x)
const round = x => x==null ? null : Math.round(x*10000)/10000
const sum = a => a.reduce((s,x)=>s+x,0)
const median = a => {
 const x=a.filter(x=>x!=null).sort((a,b)=>a-b),n=x.length
 return n ? round((x[(n-1)>>1]+x[n>>1])/2) : null
}
function group(rows, key) {
 const m = new Map()
 for (const r of rows) {
  const k = r[key]
  if (!m.has(k)) m.set(k,[])
  m.get(k).push(r)
 }
 return m
}
const col = v => v==null ? '' : /[,"\n\r]/.test(String(v)) ? '"'+String(v).replaceAll('"','""')+'"' : String(v)

async function data(){
 const host = d.DB_HOST || 'localhost'
 assert.ok(['127.0.0.1','::1','localhost'].includes(host), 'Solo localhost')
 const conn=await load('mysql2/promise').createConnection({
  host,port:Number(d.DB_PORT||3306),user:d.DB_USER||'root',password:d.DB_PASS||'',
  database:d.DB_NAME||'trading_journal',timezone:'Z',decimalNumbers:true,connectTimeout:4000
 })
 const limit = process.argv[2] == null ? 2147483647 : Number(process.argv[2])
 assert(Number.isSafeInteger(limit) && limit>=1)
 const scope=" a.version='v3' AND a.id<=?"
 const read=async sql=>(await conn.execute(sql+' WHERE '+scope,[limit]))[0]
 try {
  await conn.query('START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY')
  const [clock] = await conn.query('SELECT utc_timestamp() AS t')
  const a=await read(`SELECT a.id,a.symbol,a.direction,a.status,a.created_at,a.price,
    a.features->>'$.contract.deadline' deadline,a.features->>'$.copilot.at' ai,
    a.features->>'$.copilot.verdict.decision' voto,
    JSON_CONTAINS_PATH(a.features,'one','$.telegramSuppressedBy') suppressed,
    s.opened_at processed FROM alert_log a LEFT JOIN pending_signal s ON s.id=a.pending_signal_id`)
  const p=await read(`SELECT p.alert_log_id,p.id,p.status,p.live,p.source,p.broker,p.opened_at,p.closed_at,
    p.open_price,p.tracking_since,p.entry_spread,p.close_source,p.close_reason,p.broker_gone_at,
    p.size FROM execution_position p JOIN alert_log a ON a.id=p.alert_log_id`)
  const from=' JOIN execution_position p ON p.id=s.position_id JOIN alert_log a ON p.alert_log_id=a.id'
  const f=await read('SELECT s.position_id,s.model,s.seq,s.state,s.started_at,s.last_seen_at,s.extreme_pnl,s.extreme_at,s.gap_sec FROM execution_pnl_phase s'+from)
  const m=await read('SELECT s.position_id,s.at,s.bid,s.offer,s.pnl_capital,s.pnl_pip1 FROM execution_pnl_sample s'+from)
  return {clock:clock[0].t,a:a.sort((r,s)=>r.id-s.id),p:group(p,'alert_log_id'),f:group(f,'position_id'),m:group(m,'position_id')}
 } finally {await conn.rollback(); await conn.end()}
}

function model(ph, start){
 if(!ph.length) return {}
 const green=ph.filter(r=>r.state==='green'),red=ph.filter(r=>r.state==='red')
 const fg=green[0]
 const highest=green.toSorted((a,b)=>b.extreme_pnl-a.extreme_pnl)[0]
 const low=red.toSorted((a,b)=>a.extreme_pnl-b.extreme_pnl)
 const before=fg && low.find(b=>b.seq<fg.seq)
 const gap=sum(ph.map(r=>r.gap_sec))
 const dur=r=>r && r.gap_sec===0 && r.seq>1 ? sec(r.started_at,r.last_seen_at) : null
 const spans=green.map(dur).filter(n=>n!=null)
 const intact=ph.every((r,i)=>r.seq===i+1 && r.started_at<=r.last_seen_at && (!i || ph[i-1].last_seen_at<=r.started_at))
 const first=fg ? sec(start,fg.started_at) : null
 const observed=sec(start,ph.at(-1).last_seen_at)
 const hasGap=gap>0 || !intact
 // El marcador debe ser interpretable tanto con como sin observación hasta el horizonte.
 function reached(t){
  if(fg && first>=0 && first<=t && fg.seq>1) return 1
  if(!hasGap && observed>=t && (!fg || first>t)) return 0
  return null
 }
 return {
  observado_s:observed,huecos_s:gap,fases_validas:Number(intact),verdes_n:green.length,
  primer_verde_utc:iso(fg?.started_at),espera_s:first,primera_fase_retro:Number(fg?.seq===1),
  verde5:reached(300),verde10:reached(600),
  peor_pre_usd:before?.extreme_pnl,peor_pre_utc:iso(before?.extreme_at),
  primer_tramo_s:dur(fg),primer_pico_usd:fg?.extreme_pnl,
  max_tramo_s:spans.length ? Math.max(...spans) : null,
  suma_tramos_s:spans.length ? sum(spans) : green.length ? null : 0,
  tramos_omitidos_n:green.length-spans.length,
  mejor_usd:highest?.extreme_pnl,mejor_utc:iso(highest?.extreme_at),hasta_mejor_s:sec(start,highest?.extreme_at),
  peor_usd:low[0]?.extreme_pnl,peor_utc:iso(low[0]?.extreme_at)
 }
}

function build(a,dt){
 const attempts=(dt.p.get(a.id)||[]).toSorted((r,s)=>r.id-s.id)
 const ok=attempts.filter(p=>['open','closed'].includes(p.status) && !p.live && p.broker==='capital')
 const p=ok.length===1? ok[0] : null
 const unlinked=!attempts.length
 const state=p?p.status:unlinked?(a.suppressed?'blocked':'unlinked'):
  attempts.every(t=>t.status==='failed')?'failed':'other'
 const first=attempts[0]
 const pip=a.symbol.includes('JPY') ? .01 : .0001
 const sgn=a.direction==='BUY'?1:-1
 const ai=a.ai?new Date(a.ai):null
 const base={
  estado:state,intentos_n:attempts.length,fallidos_n:attempts.filter(i=>i.status==='failed').length,
  suprimida:a.suppressed,fin_broker_fallido:Number(state==='failed' && a.status==='broker'),
  pos_id:p?.id,origen:p?.source,procesada_utc:iso(a.processed),demora_proceso_s:sec(a.created_at,a.processed),
  intento_utc:iso(first?.opened_at),apertura_panel_utc:iso(p?.opened_at),demora_orden_s:sec(a.created_at,p?.opened_at),
  demora_tras_proceso_s:sec(a.processed,p?.opened_at),
  ia_utc:iso(ai),ia_voto:a.voto,ia_demora_s:sec(a.created_at,ai),ia_vs_orden_s:sec(p?.opened_at,ai)
 }
 if(!p) return base
 const ph=(dt.f.get(p.id)||[]).toSorted((r,s)=>r.seq-s.seq)
 const samples=(dt.m.get(p.id)||[]).toSorted((a,b)=>a.at-b.at)
 const start=p.tracking_since||p.opened_at
 const spread= p.entry_spread==null ? null:round(p.entry_spread/pip)
 const px=samples.map(s=>sgn*((sgn===1?s.bid:s.offer)-p.open_price)/pip)
 const r={
  ...base,inicio_utc:iso(start),retraso_tracking_s:sec(p.opened_at,start),
  cierre_utc:iso(p.closed_at),fin:p.close_source,motivo:p.close_reason,desaparecida_utc:iso(p.broker_gone_at),
  cola_sin_lectura_s:sec(ph.filter(z=>z.model==='capital').at(-1)?.last_seen_at,p.closed_at),
  entrada:p.open_price,spread_pips:spread,
  mejora_entrada_pips:p.open_price==null ? null:round(sgn*(a.price-p.open_price)/pip),
  muestras_n:samples.length,primera_muestra_utc:iso(samples[0]?.at),ultimo_muestreo_utc:iso(samples.at(-1)?.at),
  spread_mediana_pips:median(samples.map(t=>(t.offer-t.bid)/pip)),
  m1_mejor_pips:px.length && p.open_price!=null?round(Math.max(...px)):null,
  m1_peor_pips:px.length && p.open_price!=null?round(Math.min(...px)):null,
  m1_con_verde:samples.length ? Number(samples.some(s=>s.pnl_capital>0)):null
 }
 for (const source of ['capital','pip1']) {
  const metrics=model(ph.filter(f=>f.model===source),start)
  for(const [k,v] of Object.entries(metrics)) r[source+'_'+k]=v
 }
 return r
}
async function main(){
 const dt=await data()
 assert.equal(new Set(dt.a.map(a=>a.id)).size,dt.a.length)
 const rs=dt.a.map(a=>({alert_id:a.id,...build(a,dt)}))
 const keys=[...new Set(rs.flatMap(Object.keys))]
 const csv=[keys.map(k=>k==='alert_id'?k:'ej_'+k).join(','),...rs.map(r=>keys.map(k=>col(r[k])).join(','))].join('\n')+'\n'
 const dest=path.join(root,'investigacion','datos-privados','LAB-003',process.argv.includes('--ext297')?'ext297':'')
 fs.mkdirSync(dest,{recursive:true,mode:0o700})
 fs.writeFileSync(path.join(dest,'ejecucion.csv'),csv,{mode:0o600,flag:'wx'})
 console.log(iso(dt.clock),rs.length,dt.a.at(-1).id,crypto.createHash('sha256').update(csv).digest('hex'))
 console.log('estado',Array.from(group(rs,'estado'),([state,rows])=>[state,rows.length]))
 console.log('desfase deadline',dt.a.filter(a=>!a.deadline || sec(a.created_at,new Date(a.deadline))!==10500).length)
 for (const x of rs.filter(r=>[194,196,197].includes(r.pos_id))) console.log(JSON.stringify(x))
}
if(require.main===module) main().catch(e=>{ console.error(e.code || e.name);process.exitCode=1 })
module.exports={model,build}
