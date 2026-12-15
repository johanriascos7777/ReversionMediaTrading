// Ejecutar desde la raíz. La consulta local omite notas, cuentas, tokens y referencias del broker.
const fs=require('node:fs'),req=require('node:module').createRequire(process.cwd()+'/NestServer/package.json')
const c=req('dotenv').parse(fs.readFileSync('NestServer/.env'))
const extra=process.argv.includes('--ext297')
const out='investigacion/datos-privados/LAB-003'+(extra?'/ext297':'')
async function main(){
 fs.mkdirSync(out,{mode:0o700,recursive:true})
 if(!['127.0.0.1','::1','localhost'].includes(c.DB_HOST||'localhost'))throw Error('local')
 const db=await req('mysql2/promise').createConnection({host:c.DB_HOST||'localhost',port:+c.DB_PORT||3306,user:c.DB_USER||'root',password:c.DB_PASS||'',database:c.DB_NAME||'trading_journal',dateStrings:true})
 try {
 await db.query('START TRANSACTION READ ONLY')
 const [rows]=await db.query(`SELECT a.id alert_id,a.symbol,a.direction,a.created_at t0,a.price,a.status,a.minutes_to_ema duracion,s.opened_at proceso,
 a.features->>'$.contract.deadline' deadline,a.features->>'$.copilot.at' ia_guardada,
 a.features->>'$.copilot.verdict.decision' ia_voto,a.features->>'$.telegramSuppressedBy' is not null bloqueo,
 a.features->>'$.ema1' ema1,a.features->>'$.ema5' ema5,a.features->>'$.ema15' ema15,
 a.features->>'$.atr5' atr5,a.features->>'$.stretchAtr5' stretch,a.features->>'$.roomPips' room,
 a.features->>'$.ema15Pips' room15,a.features->>'$.extreme' extreme
 FROM alert_log a LEFT JOIN pending_signal s ON a.pending_signal_id=s.id
 WHERE a.version='v3' and a.id<=? ORDER BY a.id`,[extra?297:289])
 console.log(rows.length,rows.at(-1).t0)
 fs.writeFileSync(out+'/alertas.json',JSON.stringify(rows),{flag:'wx',mode:0o600})
 } finally{await db.rollback();await db.end()}
}
main().catch(e=>{console.error(e.code||e.name);process.exitCode=1})
