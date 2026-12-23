"""Cierre M1 primero. El cierre coincidente de M5 o M15 solo afecta al minuto siguiente."""
from pathlib import Path
import sys
import json
from collections import Counter
import pandas as pd
import numpy as np
from historia import J, V, batches, market_bars

sys.path.insert(0,str(J.parent/'LAB-008'))
from precios import sha, pip, sign, td, B, M
NA = np.nan
EPS = 1e-8
H = 175

def first(mask):
    v = np.flatnonzero(mask)
    return int(v[0]+1) if v.size else NA

def average(initial, period, minute, price, closes):
    # Niveles visibles al evaluar el extremo de cada barra futura.
    values = [initial]
    for i in range((-minute)%period, len(closes), period):
        x = price if i==0 else closes[i-1]
        values.append((2/101)*x + (1-2/101)*values[-1])
    return np.array(values)[(minute%period+np.arange(len(closes)))//period + (minute%period == 0)]

def features(b):
    series = b.close.groupby(b.index.ceil('5min')).agg(['size','last'])
    s = series.loc[series['size']==5,'last']
    ema = lambda y,k: y.ewm(span=k,adjust=False).mean()
    macd = ema(s,12)-ema(s,26)
    hist = macd-ema(macd,9)
    dh = hist.diff().where(hist.index.to_series().diff()==5*M)
    dh.iloc[:99] = NA
    return dh

class Market:
    def __init__(self,b):
        self.index = b.index
        self.minute = b.index.as_unit('s').asi8//60
        self.h,self.l,self.c = b.high.values, b.low.values, b.close.values
        self.macd = features(b)
        breaks = np.flatnonzero(np.diff(self.minute)!=1)
        self.breaks = np.r_[breaks,len(b)-1]

    def typical(self, i, p):
        # Misma hora y minuto UTC. La observación más reciente terminó ayer.
        times = self.minute[i]-1440*np.arange(1,29)
        k = np.searchsorted(self.minute,times)
        k = k[(self.minute[k]==times)&(k+H<i)]
        k = k[self.minute[k+H]==self.minute[k]+H]
        if len(k)<10: return len(k),NA
        window = k[:,None]+np.arange(1,H+1)
        up = self.h[window].max(axis=1)-self.c[k]
        down = self.c[k]-self.l[window].min(axis=1)
        scale = np.median(np.maximum(np.r_[up,down],0))/p
        return len(k),scale if scale>0 else NA

    def measure(self, a, cohort, paths):
        t = pd.Timestamp(a['t']) if 't' in a else pd.Timestamp(a['at'],unit='ms')
        symbol,side = a['symbol'],a['direction']
        p,s = pip(symbol),sign(side)
        price,e5,e15,atr,ext = (float(a[k]) for k in ('price','e5','e15','atr','extreme'))
        gap,vol,barrier = (e5-price)*s/p,atr/p,(price-ext)*s/p
        assert gap>=4-EPS and vol>0 and barrier>=-EPS
        focus = a.get('verdict')=='no_aprobado'
        r = dict(cohort=cohort,symbol=symbol,t=t,side=side,aid=a.get('aid'),id=a.get('id'),
                 selected=focus,opened=a.get('status')=='closed',record=a.get('reason'),
                 minutes=a.get('minutes'),price=price,e5=e5,e15=e15,gap=gap,atr=vol,
                 stretch=float(a['stretch']),distance=gap/vol,near=int(gap/vol<=2),
                 barrier=barrier,prior180=0,n=0)
        if t not in self.index: return r
        i = self.index.get_loc(t)
        r['err'] = abs(self.c[i]-price)/p
        r['prior180'] = int(i>=180 and self.minute[i]-self.minute[i-180]==180)
        dh = self.macd.get((t-M).floor('5min'),NA)
        r['macd'] = int(dh*s>0) if np.isfinite(dh) else NA
        end = self.breaks[np.searchsorted(self.breaks,i)]
        n = min(end-i,1440 if focus else H)
        r['n'] = n
        if n < H and not focus: return r
        sl = slice(i+1,i+1+n)
        r['days'],r['scale'] = self.typical(i,p)
        close = self.c[sl]
        ema = average(e5,5,t.minute,price,close)
        distant = average(e15,15,t.minute,price,close)
        high,low = self.h[sl],self.l[sl]
        best,worst = (high,low) if s>0 else (low,high)
        up,down = s*(best-price)/p,s*(price-worst)/p
        move,goal = s*(close-price)/p,s*(ema-price)/p
        touch = s*(best-ema)>=0
        cross = s*(close-ema)>=0
        fixed = s*(best-e5)>=0
        reverse = down >= gap-EPS
        breaking = s*(worst-ext)<=0
        twice = np.r_[False,cross[1:]&cross[:-1]]
        hit = first(touch[:H])
        m = int(hit)-1 if np.isfinite(hit) else min(n,H)
        ahead = first(fixed[:H])
        back = first(reverse[:H])
        # Ninguna barrera se da por anterior a la otra si comparten vela.
        fixed_first = np.isfinite(ahead) and (np.isnan(back) or ahead<back)
        back_first = np.isfinite(back) and (np.isnan(ahead) or back<ahead)
        r.update(hit=hit,static=ahead,opposite=back,finish=first(cross[:H]),confirm=first(twice[:H]),
                 fixed_close=first((s*(close-e5)>=0)[:H]),other=first((s*(best-distant)>=0)[:H]),
                 half=first((up>=gap/2-EPS)[:H]),broken=first(breaking[:H]),
                 fullhit=first(touch),fullstatic=first(fixed),fullother=first(s*(best-distant)>=0),
                 fullfinish=first(cross),fullconfirm=first(twice),fullbroken=first(breaking),
                 mae=down[:m].max(initial=0),mae_inc=down[:min(m+1,H)].max(initial=0),
                 mae_atr=down[:m].max(initial=0)/vol,mfe=up[:H].max(initial=0),best_min=int(up[:H].argmax()+1),
                 half15=int((up[:15]>=gap/2-EPS).any()),
                 last=move[H-1] if n>=H else NA,price15=move[14],ahead15=int(move[14]>0),
                 left15=(goal[15]-move[14])/vol,near15=int((goal[15]-move[14])/vol<=2),
                 goal_hit=goal[m] if m<H else NA,level_hit=ema[m] if m<H else NA,
                 fraction=goal[m]/gap if m<H else NA,arrived=int(m<H),original=int(np.isfinite(ahead)),
                 opposed=int(np.isfinite(back)),first_win=int(fixed_first),first_loss=int(back_first),
                 clean=int(m<H and not breaking[:m+1].any()),fast=int(m<30),
                 confirmed=int(twice[:H].any()),adverse175=down[:H].max(initial=0))
        # Control geométrico. En t+15 se conoce el cierre de ese minuto.
        mirrored = average(2*price-e5,5,t.minute,price,close[:H])
        r['mirror0'] = first(s*(worst[:H]-mirrored)<=0)
        if m>=15 and goal[15]>move[14]:
            # Ambas medias reciben los mismos cierres. La separación decae
            # únicamente con las actualizaciones posteriores al minuto 15.
            steps = ((t.minute+np.arange(15,H))//5 - (t.minute+15)//5)
            control = ema[15:H]-2*(ema[15]-close[14])*(1-2/101)**steps
            r['mirror15'] = 15+first(s*(worst[15:H]-control)<=0)
            r['pending15'] = 1
        if a.get('reason')=='ema' and m<H:
            r['diff_price'] = abs(ema[m]-float(a['exitprice']))/p
        if cohort!='tabla' and n==H:
            assert (a['reason']=='ema')==(m<H), (t,a,hit)
            assert a['minutes']==(hit if m<H else H)
            if m<H: assert r['diff_price']<1e-7
        if focus:
            assert n>=H and r['err']<1e-6
            if np.isfinite(r['fullhit']):
                j = int(r['fullhit'])-1
                r.update(fullgoal=goal[j],fullprice=best[j],fullmae=down[:j].max(initial=0),
                         fullfraction=goal[j]/gap)
            r['mae_fixed'] = down[:int(r['fullstatic'])-1 if np.isfinite(r['fullstatic']) else n].max(initial=0)
            paths[str(a['id'])] = dict(close=np.r_[0,move].round(5).tolist(),
                best=np.r_[0,up].round(5).tolist(),worst=np.r_[0,-down].round(5).tolist(),
                ema=np.r_[gap,goal].round(6).tolist(),ema15=(np.r_[e15-price,distant-price]*s/p).round(6).tolist())
        return r

def main():
    assert sha(B/'corte.jsonl')=='4d75e18e6d7561c359059f8e24c88fc96f961d15874c9ea7ca470de003814bb0'
    assert sha(V/'local.jsonl')=='ef10e3ad1af82ab4a1a123bbb1eabb17a514f3e5fa67f8ab4035425dd5ed6fd2'
    with (B/'corte.jsonl').open() as f: signals = json.loads(f.readline())
    outcomes = json.loads((V/'local.jsonl').read_text())
    for check in (B/'fuentes.sha256').read_text().splitlines():
        digest,path = check.split('  ')
        assert sha(Path(path))==digest
    market = {k:Market(x) for k,x in td().items()}
    rows, paths, seen = [],{},set()
    for a,r in zip(signals, outcomes, strict=True):
        assert a['aid']==r['aid']
        key = a['symbol'],a['t'],a['direction']
        if key in seen: continue
        seen.add(key)
        a.update(reason=r['status'],minutes=r['minutes'],exitprice=r['exitprice'])
        rows.append(market[a['symbol'].replace('/','')].measure(a,'tabla',paths))
    assert len(seen)==365 and len(paths)==7
    (V/'trayectorias.json').write_text(json.dumps(paths,allow_nan=False))
    x = pd.DataFrame(rows)
    x[x.selected].to_csv(V/'siete.csv',index=False)
    print(x[x.selected][['id','gap','distance','macd','hit','static','finish','confirm','other','half','broken',
        'fullhit','fullstatic','fullother','mae','mae_inc','mfe','price15','n']].round(3).to_string(index=False),flush=True)
    counts = []
    for symbol,year,path in batches():
        b = market_bars(symbol,year)
        data = json.loads(path.read_text())
        mkt = Market(b)
        part = [mkt.measure(a,str(year),paths) for a in data['rows']]
        counts.append(dict(par=symbol,periodo=year,barras=len(b),calentamiento=data['warm'],
                senales=len(part),completas=sum(r['n']==H for r in part)))
        rows.extend(part)
    pd.DataFrame(counts).to_csv(J/'fuentes.csv',index=False)
    pd.DataFrame(rows).to_csv(V/'medidas.csv',index=False)
    print(Counter(r['cohort'] for r in rows))

if __name__=='__main__':
    main()
