// Reproducción offline sobre el motor puro. No importa servicios de la aplicación.
import { readFileSync, writeFileSync } from 'node:fs';
import { CascadeEngine, type Bar } from '../../../NestServer/src/cascade/cascadeEngine';

const [input, symbol, output] = process.argv.slice(2);
const engine = new CascadeEngine(symbol);
if (!engine.stopExit || !engine.targetExit) throw Error('Se esperaba X4');
const roll = (minutes: number, onClose: (bar: Bar) => void) => {
  const period = minutes * 60000;
  let current: Bar | undefined;
  return (bar: Bar) => {
    const time = Math.floor(bar.time / period) * period;
    if (!current || current.time !== time) {
      if (current) onClose(current);
      current = { ...bar, time };
    } else {
      current.high = Math.max(current.high, bar.high);
      current.low = Math.min(current.low, bar.low);
      current.close = bar.close;
    }
  };
};
const m5 = roll(5, bar => engine.closedM5(bar));
const m15 = roll(15, bar => engine.closedM15(bar));
type Entry = { i: number; s: number; at: number; ema: number; pips?: number; elapsed?: number };
const entries: Entry[] = [];
for (const [j, line] of readFileSync(input, 'utf8').trim().split(/\r?\n/).entries()) {
  const [t, o, h, l, c] = line.split(',');
  const bar: Bar = { time: Date.parse(t), open: +o, high: +h, low: +l, close: +c };
  const ticks = bar.open <= bar.close ? [+o, +l, +h, +c] : [+o, +h, +l, +c];
  for (const [k, price] of ticks.entries()) {
    const events = engine.tick(price, bar.time + k * 15000);
    for (const result of events.outcomes) {
      const entry = entries[entries.length - 1];
      if (entry.at !== result.contract.openedAt) throw Error('Desfase de contrato');
      entry.elapsed = result.minutes;
      entry.pips = Math.round(result.pips * 100) / 100;
    }
    for (const signal of events.signals) {
      const i = j - 1; // el primer tick del minuto actual cierra la barra anterior
      if (i <= 4500) engine.contract = null;
      else entries.push({ i, s: signal.side, at: signal.at, ema: signal.ema5 });
    }
  }
  m5(bar);
  m15(bar);
}
writeFileSync(output, JSON.stringify(entries));
