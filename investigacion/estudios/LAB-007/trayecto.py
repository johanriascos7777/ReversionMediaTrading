"""Ampliación posterior al plan. Entradas locales, salidas agregadas."""
import json
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

D = Path('investigacion/datos-privados/LAB-007')
R = Path(__file__).resolve().parent
events, _, samples = [json.loads(s) for s in (D/'corte.jsonl').read_text().splitlines()]
positions = {p['id']: p for p in events if p['status'] == 'closed'}
a = pd.read_csv(D/'medidas12.csv', parse_dates=['start','t','end','q10']).set_index('id')
assert set(a.index) == set(positions)
a['mes'] = a.t.dt.month
a['seleccion'] = a.verdict.isin(['peligrosa','no_aprobado'])
a['plazo'] = np.where(a['first'] + a.delay <= 10500, 0,
                      np.where((a['last'] + a.delay >= 10500) & (a.gap == 0), 1, np.nan))
a['tramo60'] = a.run.ge(60).astype(int)
b = a[a.late10.eq(1)].copy()
assert len(b) == 75
minute = pd.Timedelta(minutes=1)
quotes = {}
for s in samples:
    i = s['id']
    if i not in b.index:
        continue
    at = pd.Timestamp(s['at'])
    p = positions[i]
    for k in (5,10):
        if (k-1)*minute < at-b.at[i,'start'] <= k*minute:
            if (i,k) in quotes:
                assert at > quotes[i,k][0]
            buy = p['direction']=='BUY'
            delta = Decimal(s['bid' if buy else 'offer']) - Decimal(p['entry'])
            quotes[i,k] = at, float((delta if buy else -delta)/Decimal(p['atr']))
for k in (5,10):
    b[f'd{k}'] = [quotes.get((i,k),(None,np.nan))[1] for i in b.index]
for i in b.index[b.d10.notna()]:
    assert quotes[i,10][0] == b.at[i,'q10']
    assert abs(b.at[i,'distance10']-b.at[i,'d10']) < 1e-8
print('Dos cotizaciones disponibles',len(b.dropna(subset=['d5','d10'])), 'de', len(b))
b = b.dropna(subset=['d5','d10']).copy()
b['recorta'] = b.d10 > b.d5


def pairs(d, max_dist):
    """Para distancia absoluta basta examinar parejas ordenadas sin cruces."""
    x = d[d.recorta].sort_values('d10', kind='stable').d10.to_dict()
    y = d[~d.recorta].sort_values('d10', kind='stable').d10.to_dict()
    left, right = list(x), list(y)

    @lru_cache(None)
    def best(i,j):
        if i == len(x) or j == len(y):
            return (0, 0., ())
        options = [best(i+1,j), best(i,j+1)]
        u,v = left[i],right[j]
        gap = abs(x[u]-y[v])
        if gap <= max_dist:
            n,c,q = best(i+1,j+1)
            options.append((n-1,c+gap,((u,v),)+q))
        return min(options)

    return best(0,0)[2]


def summarize(d,flag,group,target,method,links=None):
    frame = d.dropna(subset=[target])
    row = dict(muestra=group,indicador=flag,resultado=target,metodo=method,
               candidatas=len(d),faltan=len(d)-len(frame))
    if links is not None:
        assert len(set(i for pair in links for i in pair)) == len(links)*2
        left = frame.loc[[p[0] for p in links]].reset_index(drop=True)
        right = frame.loc[[p[1] for p in links]].reset_index(drop=True)
        assert left[flag].all() and not right[flag].any()
        diff = left[target]-right[target]
        row.update(solo_si=int((diff>0).sum()),solo_no=int((diff<0).sum()),
                   media_dif_atr=round((left.d10-right.d10).abs().mean(),4))
    else:
        left,right = frame[frame[flag]],frame[~frame[flag]]
    for label,g in [('si',left),('no',right)]:
        row['n_'+label] = len(g)
        row['casos_'+label] = int(g[target].sum())
    out.append(row)


def exposures(r):
    base,term = r.symbol.split('/')
    return (base,term) if r.side=='BUY' else (term,base)


links = set()
for i,r in a.iterrows():
    positive,negative = exposures(r)
    previous = a[(a.start <= r.start) & (a.start >= r.start-15*minute) & (a.symbol != r.symbol)]
    for j,s in previous.iterrows():
        pos,neg = exposures(s)
        if pos == positive or neg == negative:
            links.add((i,j))
a['coincide'] = a.index.isin([i for i,_ in links])
print('Posiciones con apertura anterior o simultánea',int(a.coincide.sum()),
      'pares únicos',len({tuple(sorted(pair)) for pair in links}))
out = []
for target in ('late30','plazo','tramo60'):
    for name,mask in [('todas',a.index), ('noviembre',a.index[a.mes==11]),
                      ('diciembre',a.index[a.mes==12]),('sin_seleccion',a.index[~a.seleccion])]:
        summarize(a.loc[mask], 'coincide', name, target, 'total')
        c = b[b.index.isin(mask)]
        summarize(c, 'recorta', name, target, 'total')
        for limit in (.2,.1):
            matched = []
            for _,frame in c.dropna(subset=[target]).groupby('mes'):
                matched.extend(pairs(frame,limit))
            summarize(c,'recorta',name,target,str(limit),matched)
    twins = sorted({tuple(sorted(pair)) for pair in links})
    ok = [(i,j) for i,j in twins if not pd.isna(a.at[i,target]+a.at[j,target])]
    print(target,'parejas con resultados conocidos y casos en ambas',
          len(ok),sum(int(a.at[i,target] and a.at[j,target]) for i,j in ok))
pd.DataFrame(out).to_csv(R/'trayecto.csv',index=False)
