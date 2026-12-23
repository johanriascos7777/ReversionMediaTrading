"""Mismo desenlace en el histórico, con series emparejadas de Capital."""
from precios import *
from contrastes import temporal, bootstrap
import gzip

def compare_cache():
    market=prices()
    totals=[]
    for sym,q in market.items():
        local=[]
        for f in sorted((Path.home()/'.cache/day-trader'/sym/'1m').glob('2026-11-*.json.gz')):
            if f.name[:10]<'2026-11-12':
                continue
            with gzip.open(f) as buf:
                local.extend(json.load(buf))
        base=pd.DataFrame(local)
        base.index=pd.to_datetime(base.t,unit='s')+M
        common=base.join(q,how='inner')
        ok=common.bc.eq(common.bid)&common.ac.eq(common.ask)
        totals.append((sym,len(common),int(ok.sum())))
    print('Solapamiento de la caché y API para verificar el reloj',totals)
    assert sum(a for _,a,_ in totals)>0
    return totals

def cases():
    feed=read(R/'replay.json')
    assert feed['source']==sha(Path('NestServer/src/cascade/cascadeEngine.ts'))
    print('Reproducción',pd.DataFrame(feed['summary']).sum(numeric_only=True).to_dict())
    raw=[]
    for r in feed['results']:
        s,u=sign(r['side']),pip(r['symbol'])
        b,a=np.transpose(r['forward'])
        mid=(b+a)/2
        q=np.array(r['lows']) if s==1 else -np.array(r['highs'])
        t=T(r['at'],unit='ms')
        h=dict(t=t,symbol=r['symbol'],side=r['side'],month=t.month,room=r['room'],
               stretch=r['stretch'],atr=r['atr']/u,shape=int(q[5:].min()>q[:5].min()+1e-12),
               cost=(a[0]-b[0])/r['atr'],cruce=int(s*(mid[0]-r['e1'])>(a[0]-b[0])*.5+1e-12))
        h['high']=int(h['cost']>=.5-EPS)
        for way,label in [(s,''),(-s,'_opp')]:
            spread=(a[1:]-b[1:]+a[0]-b[0])/2
            change=way*(mid[1:]-mid[0])
            # El primer cierre a -1 ATR invalida un par que termina en ese instante o más tarde.
            j=np.flatnonzero(change/u<=-h['atr']+EPS)
            until=int(j[0]) if len(j) else 30
            after=(change-spread)/u
            h['good'+label]=int(np.isfinite(two(after[:until])))
            h['good_mid'+label]=int(np.isfinite(two(change[:until]/u)))
            h['adverse30'+label]=int(len(j)>0)
        h['balance']=h['good']-h['good_opp']
        raw.append(h)
    return pd.DataFrame(raw)

def main():
    compare_cache()
    hist=cases()
    a=pd.read_csv(R/'alertas.csv',parse_dates=['t']).dropna(subset=['good','shape']).copy()
    base={v['aid']:v for v in lines(B/'corte.jsonl')[0]}
    def crossing(r):
        x=base[r.aid]
        return int(sign(r.side)*(float(x['price'])-float(x['e1']))/pip(r.symbol)>r.spr*.5+EPS)
    a['cruce']=a.apply(crossing,axis=1)
    a['balance']=a.good-a.good_opp
    summary=[]
    model=[]
    intervals=[]
    for label,x,month in [('historia',hist,10),('tabla',a,12)]:
        split=T(2026,month,1)
        groups=[('todos',x),('antes',x[x.t+30*M<split]),('despues',x[x.t>=split]),
                ('sin_EURGBP',x[x.symbol!='EUR/GBP'])]
        for part,g in groups+[(str(m),c) for m,c in x.groupby('month')]:
            for flag in ['high','shape','cruce']:
                for f,y in g.groupby(flag):
                    summary.append(dict(fuente=label,muestra=part,grupo=flag,valor=int(f),n=len(y),
                         resiste=int(y.good.sum()),tasa=y.good.mean(),opuesto=int(y.good_opp.sum()),
                         saldo_pp=y.balance.mean()*100,sin_spread=int(y.good_mid.sum()),
                         adversa=int(y.adverse30.sum())))
        for flag in ['high','shape','cruce']:
            for d in [1,2]:
                for target in ['good','balance']:
                    intervals.append(dict(fuente=label,**bootstrap(x,flag,target,d)))
        for part,frame in [('todos',x),('sin_EURGBP',x[x.symbol!='EUR/GBP'])]:
            for feat in ['shape','cruce']:
                for r in temporal(frame,part,split,feat):
                    if feat=='shape' or r['modelo'].endswith('cruce'):
                        model.append(dict(fuente=label,**r))
    write(summary,'replica.csv')
    write(intervals,'replica_intervalos.csv')
    write(model,'replica_pronostico.csv')
    write(hist,'simuladas.csv',True)

if __name__=='__main__':
    main()
