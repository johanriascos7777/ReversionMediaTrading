"""LAB-007. Sólo archivos privados locales. Ejecutar desde la raíz del repositorio."""
from collections import defaultdict, Counter
from pathlib import Path
import argparse
import json
import hashlib
import numpy as np
import pandas as pd

P = Path("investigacion/datos-privados")
D = P / "LAB-007"
M = pd.Timedelta(minutes=1)
S = pd.Timedelta(seconds=1)
N = np.nan
T = pd.Timestamp
parser = argparse.ArgumentParser()
parser.add_argument('--horas', type=int, choices=[12,24], default=12)
hours = parser.parse_args().horas
files = [D / "corte.jsonl"]
events, phases, samples = map(json.loads, files[0].read_text().splitlines())
bars = {}
groups, quotes = defaultdict(list), defaultdict(list)
for h in phases:
    groups[h['id'],h['model']].append(h)
for q in samples:
    quotes[q['id']].append(q)
assert len(events) == len(set(a['aid'] for a in events)) == 366
assert all(T(a['deadline']).tz_localize(None)-T(a['t']) == 175*M for a in events)
print("Alertas", Counter((a['status'],bool(a['blocked'])) for a in events))
print("Claves de mercado",len(set((a['symbol'],a['direction'],a['t']) for a in events)))


def series(symbol):
    if symbol not in bars:
        src = [f for d in (P/'LAB-003',P/'LAB-003/ext297',D)
               for f in sorted((d/'td').glob(symbol.replace('/','')+'_*.json'))]
        files.extend(src)
        rows = []
        for f in src:
            b = json.loads(f.read_text())
            assert b['meta']['symbol']==symbol and b['meta']['interval']=='1min'
            assert all(b['desde']<=x['datetime']<b['hasta_excl'] for x in b['values'])
            rows.extend(b['values'])
        df = pd.DataFrame(rows)
        df.index = pd.to_datetime(df.datetime)+M
        assert df.index.is_unique and df.index.is_monotonic_increasing
        df = df[['open','high','low','close']].astype(float)
        assert np.isfinite(df.values).all() and (df.high>=df[['open','close']].max(axis=1)).all()
        assert (df.low<=df[['open','close']].min(axis=1)).all()
        ny = (df.index-M).tz_localize('UTC').tz_convert('America/New_York')
        day,hour = ny.weekday,ny.hour
        openfx = ~(((day==4)&(hour>=17))|(day==5)|((day==6)&(hour<17)))
        df = df[openfx].copy()
        df['ema'] = df.close.ewm(span=100,adjust=False).mean()
        bars[symbol] = df
        print(symbol,len(rows),len(df),df.index[-1])
    return bars[symbol]


def phase(a,model):
    h = groups[a['id'],model]
    t = T(a['tracking_since'] or a['opened_at'])
    assert t==T(a['opened_at']) and h and (model=='pip1' or h[0]['state']=='red')
    assert all(x['seq']==i+1 and x['started_at']<=x['last_seen_at'] for i,x in enumerate(h))
    g = [x for x in h if x['state']=='green']
    first = (T(g[0]['started_at'])-t)/S if g else N
    last = (T(h[-1]['last_seen_at'])-t)/S
    # Si la primera fase roja incluye un hueco, no sabemos en qué segundo ocurrió.
    # Una lectura positiva sí confirma presencia antes del plazo aun con huecos.
    def late(minutes):
        if first<=minutes*60:
            return 0
        if last>=minutes*60 and not h[0]['gap_sec']:
            return 1
        return N
    best = max(g,key=lambda x:float(x['extreme_pnl'])) if g else {}
    return dict(first=first, last=last, gap=sum(x['gap_sec'] for x in h),
                **{f'late{k}':late(k) for k in (10,30,60,175)},
                prior=float(h[0]['extreme_pnl']) if h[0]['state']=='red' else N, green=sum(
                    (T(x['ended_at'] or x['last_seen_at'])-T(x['started_at']))/S for x in g),
                run=max(((T(x['last_seen_at'])-T(x['started_at']))/S
                         for x in g if x['seq']>1 and not x['gap_sec']),default=0),
                best=float(best.get('extreme_pnl',N)),
                best_s=(T(best['extreme_at'])-t)/S if best else N)


def factors(a):
    t,sym = T(a['t']),a['symbol']
    start,end = T(a['opened_at']),T(a['closed_at'])
    sign = 1 if a['direction']=='BUY' else -1
    pip = .01 if 'JPY' in sym else .0001
    entry,spread,price,atr,e1,e5 = (float(a[k]) for k in ['entry','spread','price','atr','e1','e5'])
    q = [x for x in quotes[a['id']] if start<=T(x['at'])<=start+10*M]
    def mid(x):
        return (float(x['bid'])+float(x['offer']))/2
    ok = (q and T(q[0]['at'])<=start+M and T(q[-1]['at'])>=start+9*M
          and all(0*S<T(y['at'])-T(x['at'])<=90*S for x,y in zip(q,q[1:])))
    drift = sign*(mid(q[-1])-mid(q[0]))/atr if ok else N
    r = dict(id=a['id'],aid=a['aid'],symbol=sym,side=a['direction'],t=t,
             cot=t-pd.Timedelta(hours=5),start=start,end=end,verdict=a['verdict'],
             source=a['source'],tp=a['close_source']=='TP' and float(a['realized_pnl'] or 0)>0,
             delay=(start-t)/S,spread=spread/pip,atr=atr/pip,cost=spread/atr,
             room=sign*(e5-price)/pip,stretch=float(a['stretch']),drift=drift,
             q10=T(q[-1]['at']) if ok else pd.NaT,
             distance10=sign*(float(q[-1]['bid' if sign==1 else 'offer'])-entry)/atr if ok else N,
             **phase(a,'capital'),**{'p_'+k:v for k,v in phase(a,'pip1').items()})
    df = series(sym).reindex(pd.date_range(t-59*M,t+hours*60*M,freq='min'))
    pre = df.iloc[:60]
    r['err'] = abs(df.at[t,'close']-price)/pip
    if not r['err']<=1+1e-8:
        return r
    if pre.close.notna().all():
        # Se fija el cierre del disparo al precio guardado. Invertir la EMA con ese ancla.
        path = pre.close.to_numpy(copy=True)
        path[-1] = price
        j = int(np.argmin(path*sign))
        ref = e1
        for c in path[:j:-1]:
            ref += (ref-c)*2/99
        gap = sign*(ref-path[j])
        r['age'] = 59-j
        r['part'] = sign*(price-path[j])/gap if gap>0 else N
        r['emaerr'] = abs(pre.ema.iloc[-1]-e1)/pip
        r['breakout'] = int(sign*price>max(path[-16:-1]*sign)+1e-10)
    values = df.close.values[60:]
    holes = np.flatnonzero(~np.isfinite(values))
    length = int(holes[0]) if holes.size else len(values)
    r['length'] = length
    # Sólo cierres M1 posteriores al inicio de la solicitud. No unir el viernes al domingo.
    ix = np.arange(1,length+1)
    valid = ix>(start-t)/M
    ix = ix[valid]
    move = sign*(values[:length][valid]-entry)/pip
    for name,c in [('zero',0),('half',.5),('full',1)]:
        net = move-c*spread/pip
        yes = net>1e-8
        pair = np.flatnonzero(yes[1:] & yes[:-1])
        k = int(pair[0]+1) if pair.size else None
        r[name] = ix[k] if k is not None else N
        if name=='half' and len(net):
            r['down'] = max(0,-np.min(net[:k+1 if k is not None else None]))
            r['adv_atr'] = r['down']*pip/atr
            r['time'] = t+int(ix[k])*M-pd.Timedelta(hours=5) if k is not None else pd.NaT
            r['after_close'] = t+int(ix[k])*M>end if k is not None else None
            other = sign*(values[:length][valid]-float(a['extreme']))/pip
            hits = np.flatnonzero(other < -1e-8)
            r['break_min'] = int(ix[hits[0]]) if hits.size else N
            r['prior_extreme'] = int((other[:k+1 if k is not None else None]<-1e-8).any())
            r['down175'] = max(0,-np.min(net[ix<=175])) if (ix<=175).any() else N
            r['beyond'] = max(0,-np.min(other[:k+1 if k is not None else None]))
            # Control de dirección, mismo ancla histórica a t0 y mismo coste para ambos lados.
            base = sign * (values[:length]-price)/pip
            for label,way in [('same',1),('opposite',-1)]:
                x = way*base > spread/pip+1e-8
                j = np.flatnonzero(x[:-1] & x[1:])
                r[label] = int(j[0]+2) if j.size else N
    return r


rows = [factors(a) for a in events if a['status']=='closed' and a['broker']=='capital' and not a['live']]
assert len(rows)==240
pd.DataFrame(rows).to_csv(D/f'medidas{hours}.csv',index=False)
(D/'fuentes.sha256').write_text(''.join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f}\n" for f in sorted(files)))
