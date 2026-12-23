"""LAB-008. Reproducción local con históricos privados, sin conexión."""
import json
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
import pandas as pd

folder = Path('investigacion/datos-privados')
B, R = folder/'LAB-007', folder/'LAB-008'
L = Path(__file__).resolve().parent
M, S = pd.Timedelta('1min'), pd.Timedelta('1s')
T, NA = pd.Timestamp, np.nan
COT = pd.Timedelta(hours=5)
EPS = 1e-7
def read(p):
    return json.loads(p.read_text())

def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines()]

def pip(sym):
    return .01 if 'JPY' in sym else .0001

def sign(side):
    return 1 if side=='BUY' else -1

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(d, name, private=False):
    pd.DataFrame(d).to_csv((R if private else L)/name, index=False, float_format='%.9g')

def td():
    series = {}
    for symbol in ['EURGBP','EURJPY','EURUSD','GBPJPY','GBPUSD','USDJPY']:
        rows=[]
        for d in (folder/'LAB-003',folder/'LAB-003/ext297',B):
            for f in sorted((d/'td').glob(symbol+'_*.json')):
                v=read(f)
                assert v['meta']['symbol'].replace('/','') == symbol
                rows.extend(v['values'])
        b=pd.DataFrame(rows)
        b.index=pd.to_datetime(b.datetime)+M
        assert b.index.is_unique and b.index.is_monotonic_increasing
        ny=(b.index-M).tz_localize('UTC').tz_convert('America/New_York')
        day,hour=ny.weekday,ny.hour
        mask=~(((day==4)&(hour>=17))|(day==5)|((day==6)&(hour<17)))
        series[symbol]=b.loc[mask,['low','high','close']].astype(float)
    return series

def prices():
    series={}
    windows=sorted((R/'precios').glob('*.json'))
    assert len(windows)==155
    for sym in sorted(set(f.name.split('_')[0] for f in windows)):
        rows=[]
        for f in windows:
            if f.name.startswith(sym+'_'):
                d=read(f)
                assert d['epic']==sym
                assert all(d['s']<=row[0]<=d['end'] for row in d['data'])
                rows.extend(d['data'])
        b=pd.DataFrame(rows,columns=['t','ob','oa','bid','ask']).sort_values('t')
        b.index=pd.to_datetime(b.t,unit='m')+M
        assert b.index.is_unique and (b.ask>=b.bid).all() and (b.oa>=b.ob).all()
        assert np.isfinite(b.values).all() and (b.values>0).all()
        series[sym]=b[['ob','oa','bid','ask']]
    print('Ventanas y barras',len(windows),sum(len(x) for x in series.values()))
    return series

def positive(x):
    return x>EPS

def two(x):
    a=positive(x)
    p=np.flatnonzero(a[1:] & a[:-1])
    return int(p[0]+2) if p.size else NA

def first(v):
    a=np.flatnonzero(v)
    return int(a[0]+1) if a.size else NA

def trigger(a, market, hist):
    # Solo información hasta el cierre M1 de la alerta.
    t,sy=T(a['t']),a['symbol'].replace('/','')
    u,sg=pip(sy),sign(a['direction'])
    price,atr,e5=float(a['price']),float(a['atr']),float(a['e5'])
    r=dict(aid=a['aid'],id=a['id'],symbol=a['symbol'],side=a['direction'],t=t,
           opened=int(a['status']=='closed'),sel=int(a['verdict'] in ('peligrosa','no_aprobado')),
           room=sg*(e5-price)/u,atr=atr/u,stretch=float(a['stretch']),month=t.month)
    pre=hist[sy].reindex(pd.date_range(end=t,periods=10,freq='min'))
    r['err']=abs(pre.close.iloc[-1]-price)/u
    if not pre.isna().any().any() and r['err']<=1+EPS:
        v=pre.low.values if sg>0 else -pre.high.values
        r['shape']=int(min(v[-5:])>min(v[:5])+1e-12)
        r['delta']=float((min(v[-5:])-min(v[:5]))/atr)
    m=market[sy]
    if t in m.index:
        bid,ask=m.at[t,'bid'],m.at[t,'ask']
        r['spr']=(ask-bid)/u
        r['cost']=(ask-bid)/atr
        r['price_err']=((ask+bid)/2-price)/u
        r['high']=int(r['cost']>=.5-EPS)
        r['goal']=r['room']/2
        r['consumed']=int(r['spr']+EPS>=r['goal'])
    return r

def signal_path(a,r,frame):
    if 'spr' not in r:
        return
    d,u=sign(r['side']),pip(r['symbol'])
    t=r['t']
    q=frame.reindex(pd.date_range(t,periods=176,freq='min'))
    missing=np.flatnonzero(q.bid.isna().to_numpy())
    n=int(missing[0]-1) if len(missing) else 175
    r['coverage']=n
    if n<30:
        return
    bid,ask=q.bid.values[:n+1],q.ask.values[:n+1]
    mid=(bid+ask)*.5
    for way,suffix in [(d,''),(-d,'_opp')]:
        net=((bid[1:]-ask[0]) if way>0 else (bid[0]-ask[1:]))/u
        gross=way*(mid[1:]-mid[0])/u
        assert np.max(np.abs(net-(gross-((ask[0]-bid[0])+(ask[1:]-bid[1:]))/(2*u))))<1e-6
        adverse=first(gross<=-r['atr']+EPS)
        pair=two(net)
        r['pair30'+suffix]=int(pair<=30)
        r['good'+suffix]=int(pair<=30 and (np.isnan(adverse) or pair<adverse))
        r['good_mid'+suffix]=int(two(gross)<=30 and (np.isnan(adverse) or two(gross)<adverse))
        r['adverse30'+suffix]=int(adverse<=30)
        r['mae30'+suffix]=max(0,-gross[:30].min())/r['atr']
        if n==175:
            r['pair175'+suffix]=int(pair<=175)
    beyond=d*(mid[1:]-float(a['extreme']))/u
    r['break30']=int((beyond[:30]<-EPS).any())

def execution(a,r,frame,db):
    t,start=r['t'],db.at[a['id'],'api_start']
    d,u,entry=sign(a['direction']),pip(a['symbol']),float(a['entry'])
    extension=r['sel'] or np.isnan(db.at[a['id'],'first'])
    horizon=1440 if extension else 175
    q=frame.reindex(pd.date_range(t+M,periods=horizon,freq='min'))
    missing=np.flatnonzero(q.bid.isna().to_numpy())
    n=int(missing[0]) if len(missing) else horizon
    r['obs']=n
    past_open=int((start-t)//M)
    if n<=past_open:
        return
    bid,ask=q.bid.values[past_open:n],q.ask.values[past_open:n]
    mid=(ask+bid)*.5
    net=d*((bid if d>0 else ask)-entry)/u
    pair=two(net)
    k=int(pair) if np.isfinite(pair) else len(net)
    r['ret']=pair+past_open
    r['first_c']=first(positive(net))+past_open
    r['down']=max(0,-net[:k].min())
    r['at_down']=past_open+int(np.argmin(net[:k]))+1
    r['worst_spread']=max((ask[:k]-bid[:k])/u)
    r['beyond']=first(d*(mid[:k]-float(a['extreme']))/u < -EPS)+past_open
    r['ret_flat']=two(d*(mid-entry)/u-float(a['spread'])/(2*u))+past_open
    # Las dos trayectorias usan el mismo medio histórico y un coste de 1 pip o cero por vuelta.
    r['ret_mid']=two(d*(mid-entry)/u+float(a['spread'])/(2*u))+past_open
    r['ret_one']=two(d*(mid-entry)/u+float(a['spread'])/(2*u)-1)+past_open
    r['ret_date']=t+r['ret']*M if np.isfinite(pair) else pd.NaT
    r['horizon']=horizon
    r['stop_at']=t+n*M
    r['spread0']=float(a['spread'])/u
    r['entry']=entry

def execute():
    db=pd.read_csv(B/'medidas24.csv').set_index('id')
    db['api_start']=pd.Series({e['id']:T(e['at']) for e in read(R/'actividad.json') if e['opening'] and e['id']>0})
    assert db.api_start.notna().all()
    alerts,_,_=lines(B/'corte.jsonl')
    assert len(alerts)==366 and len(db)==240
    unique={}
    for a in alerts:
        key=(a['symbol'],a['direction'],a['t'])
        if key in unique:
            assert unique[key]['status']==a['status']=='failed'
        else:
            unique[key]=a
    assert len(unique)==365
    market,hist=prices(),td()
    base=[trigger(a,market,hist) for a in unique.values()]
    write(base,'antes.csv',True)
    for a,r in zip(unique.values(),base):
        frame=market[a['symbol'].replace('/','')]
        signal_path(a,r,frame)
        if a['status']=='closed':
            execution(a,r,frame,db)
    d=pd.DataFrame(base)
    assert set(d.loc[d.opened.eq(1),'id'])==set(db.index)
    write(d,'alertas.csv',True)
    print('Registros',len(d),'con cobertura y forma',d[['spr','shape','good','pair175','ret']].count().to_dict())
    print('Cobertura hasta 30 y forma',len(d.dropna(subset=['shape','good'])))
    watch=d[d.id.isin(db[db['first'].isna()|db.verdict.isin(['peligrosa','no_aprobado'])].index)]
    print(watch[['id','symbol','shape','spr','spread0','obs','ret','down','ret_flat','ret_one','ret_mid','beyond']].round(2).to_string(index=False))

if __name__=='__main__':
    execute()
