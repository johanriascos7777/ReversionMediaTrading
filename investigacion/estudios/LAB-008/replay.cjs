/** Motor puro, sin servicios, acceso a red ni cambios de producción. Node 24. */
const {readFileSync,writeFileSync,readdirSync}=require('node:fs')
const {join,resolve,relative}=require('node:path')
const {homedir}=require('node:os')
const {gunzipSync}=require('node:zlib')
const {createHash}=require('node:crypto')
const assert=require('node:assert/strict')
const {stripTypeScriptTypes}=require('node:module')
const file=resolve(__dirname,'../../../NestServer/src/cascade/cascadeEngine.ts')
const dir=resolve(__dirname,'../../datos-privados/LAB-008')
const start='2026-07-28',last='2026-11-11'
const step=60000
const manifest=[], results=[]
const summary=[]
const average=(a,b)=>(a+b)/2
const hash=b=>createHash('sha256').update(b).digest('hex')
const out=(name,s)=>writeFileSync(join(dir,name),s,{mode:0o600})
const roll=(length,close)=>{
 let current
 return bar=>{
  const k=step*length,time=Math.floor(bar.time/k)*k
  if(!current||time!==current.time){
   if(current)close(current)
   current={...bar,time}
  }else{
   current.high=Math.max(current.high,bar.high)
   current.low=Math.min(current.low,bar.low)
   current.close=bar.close
  }
 }
}
async function main(){
 const source=readFileSync(file,'utf8')
 assert(!/^import /m.test(source))
 const js=stripTypeScriptTypes(source,{mode:'transform'})
 const {CascadeEngine}=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
 for(const symbol of ['EUR/USD','EUR/GBP','EUR/JPY','GBP/USD','GBP/JPY','USD/JPY']){
  const epic=symbol.replace('/','')
  const path=join(homedir(),'.cache/day-trader',epic,'1m')
  const files=readdirSync(path).filter(f=>f.endsWith('.json.gz')&&f.slice(0,10)>=start&&f.slice(0,10)<=last).sort()
  const bars=[]
  let invalid=0
  for(const f of files){
   const buffer=readFileSync(join(path,f))
   manifest.push(hash(buffer)+'  '+relative(homedir(),join(path,f)))
   const items=JSON.parse(gunzipSync(buffer))
   for(const r of items){
    const time=r.t*1000
    assert(time%step===0 && (!bars.length||time>bars.at(-1).time))
    assert(new Date(time).toISOString().slice(0,10)===f.slice(0,10))
    if(!['o','h','l','c'].every(k=>r['a'+k]>=r['b'+k]&&r['b'+k]>0)){invalid++;continue}
    const bar={time,open:average(r.bo,r.ao),close:average(r.bc,r.ac),high:average(r.bh,r.ah),low:average(r.bl,r.al),bid:r.bc,ask:r.ac}
    assert(bar.high>=Math.max(bar.close,bar.open)&&bar.low<=Math.min(bar.close,bar.open))
    bars.push(bar)
   }
  }
  const engine=new CascadeEngine(symbol)
  engine.stopExit=false
  engine.targetExit=false
  const m5=roll(5,b=>engine.closedM5(b)),m15=roll(15,b=>engine.closedM15(b))
  let n=0,valid=0,warm=0
  for(let j=0;j<bars.length;j++){
   const b=bars[j]
   // Los extremos se usan para el rango de la barra ya cerrada.
   for(const [k,x] of [b.open,b.low,b.high,b.close].entries()){
    const e=engine.tick(x,b.time+k*15000)
    for(const z of e.signals){
     const i=j-1
     assert(k===0&&bars[i].time+step===z.at&&bars[i].close===z.price)
     if(i<=4500){engine.contract=null;warm++;continue}
     n++
     if(!bars[i+30]||bars[i+30].time-bars[i-9].time!==39*step)continue
     const prev=bars.slice(i-9,i+1)
     const forward=bars.slice(i,i+31).map(v=>[v.bid,v.ask])
     results.push({symbol,at:z.at,side:z.direction,e1:z.ema1,e5:z.ema5,atr:z.atr5,
       stretch:z.stretchAtr5,room:z.roomPips,extreme:z.extreme,
       lows:prev.map(v=>v.low),highs:prev.map(v=>v.high),forward})
     valid++
    }
   }
   m5(b)
   m15(b)
  }
  summary.push({symbol,files:files.length,rows:bars.length,invalid,warm,signals:n,valid})
 }
 console.table(summary)
 out('origen-cache.sha256',manifest.join('\n')+'\n')
 out('replay.json',JSON.stringify({source:hash(source),summary,results})+'\n')
}
main().catch(err=>{console.error(err.message);process.exitCode=1})
