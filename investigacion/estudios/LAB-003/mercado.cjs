// Descarga histórica finita para análisis personal. Autorización por cabecera, sin rotación ni cambios de configuración.
const fs=require('node:fs'),req=require('node:module').createRequire(process.cwd()+'/NestServer/package.json')
const extra=process.argv.includes('--ext297')
const out='investigacion/datos-privados/LAB-003'+(extra?'/ext297':''),dir=out+'/td'
const rows=JSON.parse(fs.readFileSync(out+'/alertas.json'))
const key=req('dotenv').parse(fs.readFileSync('NestServer/.env')).TWELVE_DATA_API_KEY.split(',')[0].trim()
const iso=ms=>new Date(ms).toISOString().slice(0,19).replace('T',' ')
const delay=t=>new Promise(r=>setTimeout(r,t))
const from=s=>Date.parse(s.replace(' ','T')+'Z')
async function get(path){
 const r=await fetch('https://api.twelvedata.com/'+path,{headers:{Authorization:'apikey '+key},redirect:'error',signal:AbortSignal.timeout(30000)})
 if(!r.ok) throw Error('http '+r.status)
 const b=await r.json()
 if(b.status==='error')throw Error('proveedor '+Number(b.code))
 return b
}
async function main(){
 fs.mkdirSync(dir,{mode:0o700,recursive:true})
 const tasks=[]
 for(const symbol of ['GBP/JPY','GBP/USD','EUR/JPY','EUR/USD','EUR/GBP','USD/JPY']){
  if(extra){
   if(!rows.some(v=>v.alert_id>=289 && v.symbol===symbol))continue
   const prefix=symbol.replace('/','')+'_'
   const orig='investigacion/datos-privados/LAB-003/td/'
   const prev=fs.readdirSync(orig).filter(v=>v.startsWith(prefix)).sort().at(-1)
   let start=from(JSON.parse(fs.readFileSync(orig+prev)).hasta_excl)
   const cut=from('2026-12-14 12:43:00')
   while(start<cut){
    const end=Math.min(start+4950*60000,cut)
    const file=dir+'/'+prefix+iso(start).replace(/[^0-9]/g,'')+'.json'
    if(!fs.existsSync(file))tasks.push({symbol,start,end,file})
    start=end
   }
   continue
  }
  const times=rows.filter(r=>r.symbol===symbol).map(r=>from(r.t0))
  let end=Math.max(...times)+180*60000, min=Math.min(...times)-5*86400000
  while(end>min){
   let start=Math.max(min,end-4950*60000)
   const file=dir+'/'+symbol.replace('/','')+'_'+iso(start).replace(/[^0-9]/g,'')+'.json'
   if(!fs.existsSync(file)&&times.some(t=>t+180*60000>start&&t-5*86400000<end))tasks.push({symbol,start,end,file})
   end=start
  }
 }
 if(!tasks.length)return
 if(!process.argv.includes('--descargar')||tasks.length>72)throw Error('Revisar cuota y solicitar --descargar')
 const info=await get('api_usage')
 if(info.plan_category!=='basic'||info.plan_daily_limit-info.daily_usage<tasks.length+150||info.plan_limit<8)throw Error('cuota')
 console.log('Ventanas',tasks.length)
 let last=0
 for(const {symbol,start,end,file} of tasks){
  if(Date.now()<last+10300)await delay(last+10300-Date.now())
  last=Date.now()
  // El corte actual puede no tener 175 minutos de futuro. Solo se piden velas cerradas.
  const stop=Math.min(end, Math.floor((Date.now()-90000)/60000)*60000)
  const q=new URLSearchParams({symbol,interval:'1min',start_date:iso(start),end_date:iso(stop-1000),timezone:'UTC',order:'ASC',outputsize:'5000'})
  const b=await get('time_series?'+q)
  if(b.meta?.symbol!==symbol||b.meta?.interval!=='1min'||!b.values?.length)throw Error('respuesta inválida')
  fs.writeFileSync(file,JSON.stringify({obtenido:new Date().toISOString(),desde:iso(start),hasta_excl:iso(stop),meta:b.meta,values:b.values}),{flag:'wx',mode:0o600})
  console.log(symbol,b.values.length,b.values[0].datetime,b.values.at(-1).datetime)
 }
}
main().catch(e=>{console.error(e.name,/^(http |proveedor |cuota|respuesta |Revisar )/.test(e.message)?e.message:'interrumpido');process.exitCode=1})
