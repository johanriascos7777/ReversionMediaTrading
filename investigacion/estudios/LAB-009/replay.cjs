// Node 24. Lee M1 locales mediante stdin. Solo importa código puro, sin servicios.
const { readFileSync } = require('node:fs')
const { resolve } = require('node:path')
const assert = require('node:assert/strict')
const { stripTypeScriptTypes } = require('node:module')
const { createHash } = require('node:crypto')
const file = resolve(__dirname, '../../../NestServer/src/cascade/cascadeEngine.ts')
const M = 60000
function roll(minutes, update) {
  let current
  return bar => {
    const time = Math.floor(bar.time / (minutes*M)) * minutes*M
    if (!current || current.time !== time) {
      if (current) update(current)
      current = { ...bar, time }
    } else {
      current.high = Math.max(current.high, bar.high)
      current.low = Math.min(current.low, bar.low)
      current.close = bar.close
    }
  }
}
async function main() {
  const source = readFileSync(file, 'utf8')
  assert.equal(createHash('sha256').update(source).digest('hex'),
    '94664b5cae91c57fc8a59f37ed7adb2b2d6d793e9de694106b82dca788541fec')
  const js = stripTypeScriptTypes(source, {mode:'transform'})
  const { CascadeEngine } = await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
  const symbol = process.argv[2]
  const engine = new CascadeEngine(symbol)
  engine.stopExit = false
  engine.targetExit = false
  const m5 = roll(5,b => engine.closedM5(b))
  const m15 = roll(15,b => engine.closedM15(b))
  const rows = []
  let previous, i = 0, warm = 0
  // Binario de cinco doubles por fila, marca UTC de apertura en ms.
  const input = readFileSync(0)
  assert.equal(input.length % 40, 0)
  for (let offset = 0; offset < input.length; offset += 40, ++i) {
    const [time,open,high,low,close] = [0,8,16,24,32].map(k => input.readDoubleLE(offset+k))
    assert(time%M === 0 && (!previous || previous.time < time))
    const bar = { time, open, high, low, close }
    for (const [k,price] of [open,low,high,close].entries()) {
      const event = engine.tick(price,time+k*15000)
      for (const end of event.outcomes) {
        const last = rows.at(-1)
        assert(last && !last.reason && end.contract.openedAt === last.at)
        Object.assign(last,{reason:end.reason,minutes:end.minutes,exitprice:end.exitPrice})
      }
      for (const z of event.signals) {
        assert(k === 0 && previous.time + M === z.at && previous.close === z.price)
        if (i-1 <= 4500) { engine.contract = null; warm++; continue }
        rows.push({ symbol, at:z.at, direction:z.direction, price:z.price, atr:z.atr5,
          e1:z.ema1, e5:z.ema5, e15:z.ema15, stretch:z.stretchAtr5, extreme:z.extreme })
      }
    }
    m5(bar)
    m15(bar)
    previous = bar
  }
  process.stdout.write(JSON.stringify({warm,rows}))
}
main().catch(error => { console.error(error.message); process.exitCode=1 })
