"""Resume el corte local sin consultar MySQL. Solo biblioteca estándar."""
from csv import DictReader
from collections import Counter
from pathlib import Path
from statistics import median
from sys import argv

src = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[3] / 'datos-privados/LAB-003/ejecucion.csv'
with src.open(encoding='utf-8') as f:
    rows = [{k.removeprefix('ej_'): v for k,v in r.items()} for r in DictReader(f)]
assert len({r['alert_id'] for r in rows}) == len(rows)
assert all(not r['apertura_panel_utc'] for r in rows if r['estado'] in {'failed','unlinked','blocked'})
assert all(not r['capital_primer_verde_utc'] for r in rows if not r['capital_espera_s'])
print('Corte', len(rows), 'máximo', max(int(r['alert_id']) for r in rows))
print('Estado', Counter(r['estado'] for r in rows))
print('Cierre broker en fallos', sum(int(r['fin_broker_fallido']) for r in rows))
print('IA', Counter(r['ia_voto'] or 'sin veredicto' for r in rows))
closed = [r for r in rows if r['estado']=='closed']
print('Cerradas', len(closed))
print('IA frente a reserva', Counter((r['origen'], 'antes' if float(r['ia_vs_orden_s'])<0 else 'después' if float(r['ia_vs_orden_s'])>0 else 'igual') for r in closed if r['ia_vs_orden_s']))
print('Muestras', sum(int(r['muestras_n']) for r in closed))
for m in ('capital_', 'pip1_'):
    print(m, 'fases', Counter('ausentes' if not r[m+'verdes_n'] else 'verde' if int(r[m+'verdes_n']) else 'sin verde observado' for r in closed))
    for n in (5,10):
        print(m, n, Counter(r[m+'verde'+str(n)] or 'sin resolver' for r in closed))
    for n in (30,60,120,300):
        print(m, 'algún tramo documentado de al menos', n,'s', sum(float(r[m+'max_tramo_s'] or -1)>=n for r in closed))
def hit(r,m):
    return int(int(r[m+'verdes_n'])>0)
measured=[r for r in closed if r['capital_verdes_n'] and r['pip1_verdes_n'] and r['m1_con_verde']]
print('Transiciones Capital a pip1',Counter((hit(r,'capital_'),hit(r,'pip1_')) for r in measured))
print('Transiciones de fases Capital a muestras',Counter((hit(r,'capital_'),int(r['m1_con_verde'])) for r in measured))
print('Huecos internos y cierre tardío',Counter((int(r['capital_huecos_s'])>0,float(r['cola_sin_lectura_s'])>60) for r in measured))
clean = [r for r in measured if r['capital_fases_validas']=='1' and int(r['capital_huecos_s'])==0 and 0<=float(r['cola_sin_lectura_s'])<=60]
green = [r for r in clean if hit(r,'capital_')]
print('Sensibilidad sin huecos marcados y desfase final 0 a 60 s', len(clean), 'con verde', len(green))
if green:
    print('Espera y tiempo al mejor (medianas condicionales en segundos)',*[median(float(r[k]) for r in green) for k in ('capital_espera_s','capital_hasta_mejor_s')])
    print('Verde de 60 s en primera fase y en cualquier fase',*[sum(float(r[k] or -1)>=60 for r in green) for k in ('capital_primer_tramo_s','capital_max_tramo_s')])
    print('Mejor al menos 10 min después del primer verde',sum(float(r['capital_hasta_mejor_s'])-float(r['capital_espera_s'])>=600 for r in green))
for r in closed:
    if r['pos_id'] not in {'194','196','197'}: continue
    print('Posición y alerta',r['pos_id'],r['alert_id'])
    for key in ('demora_orden_s','entrada','spread_pips','mejora_entrada_pips','capital_espera_s','capital_primer_tramo_s','capital_max_tramo_s','capital_suma_tramos_s','capital_peor_pre_usd','capital_mejor_usd','capital_peor_usd','m1_con_verde'):
        print(' ',key,r[key])

# El corte de señales es independiente del estado mutable de ejecución.
canonical = src.with_name('alertas.json')
if canonical.is_file():
    from datetime import datetime
    import json
    with canonical.open(encoding='utf-8') as inp:
        raw = json.load(inp)
    signals = {str(s['alert_id']): s for s in raw}
    assert len(signals)==len(raw) and set(signals)=={r['alert_id'] for r in rows}
    for r in rows:
        s=signals[r['alert_id']]
        assert (s['ia_voto'] or '')==r['ia_voto']
        assert int(s['bloqueo'])==int(r['suprimida'])
        if s['proceso']:
            delay=(datetime.fromisoformat(s['proceso'])-datetime.fromisoformat(s['t0'])).total_seconds()
            assert abs(delay-float(r['demora_proceso_s']))<0.001
        if r['pos_id'] in {'194','196','197'}:
            pp=.01 if s['symbol'].endswith('JPY') else .0001
            direction=1 if s['direction']=='BUY' else -1
            print('A'+r['alert_id'], 'estirón, ATR, espacio, espacio/ATR, avance desde extremo, cruce M1',
                  *[round(x,5) for x in (float(s['stretch']),float(s['atr5'])/pp,float(s['room']),
                      float(s['room'])*pp/float(s['atr5']),direction*(float(s['price'])-float(s['extreme']))/pp,
                      direction*(float(s['price'])-float(s['ema1']))/pp)])
    print('Cortes compatibles')
