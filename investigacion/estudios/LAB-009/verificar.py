"""Segunda cuenta, minuto a minuto, para las señales originales. Sin importar el cálculo vectorizado."""
from pathlib import Path
import sys
import json
import math
import pandas as pd

J = Path(__file__).resolve().parent
V = J.parents[1]/'datos-privados/LAB-009'
sys.path.insert(0,str(J.parent/'LAB-008'))
from precios import td, pip, B

def equal(v,u):
    return (pd.isna(v) and pd.isna(u)) or v==u

def main():
    with (B/'corte.jsonl').open() as f: source = {int(a['aid']):a for a in json.loads(f.readline())}
    series = td()
    data = pd.read_csv(V/'medidas.csv',parse_dates=['t'])
    paths = json.loads((V/'trayectorias.json').read_text())
    x = data[(data.cohort=='tabla')&(data.n>=175)&(data.err<=1+1e-8)]
    assert len(x)==333
    for r in x.itertuples():
        a=source[r.aid]
        p = float(a['price'])
        u = pip(a['symbol'])
        s = 1 if a['direction']=='BUY' else -1
        fixed = float(a['e5'])
        base = series[a['symbol'].replace('/','')]
        future = base.loc[r.t:].iloc[1:1+r.n]
        assert (future.index[-1]-r.t).total_seconds()==r.n*60
        levels = {'hit':fixed,'mirror0':2*p-fixed,'other':float(a['e15'])}
        times = {}
        last = p
        was = False
        mae = 0.
        for k,bar in enumerate(future.itertuples(),1):
            start = bar.Index-pd.Timedelta(minutes=1)
            for key,level in list(levels.items()):
                if start.minute%(15 if key=='other' else 5)==0:
                    levels[key] = (99*level+2*last)/101
            if k==16 and 'hit' not in times and s*(levels['hit']-last)>0:
                levels['mirror15'] = 2*last-levels['hit']
            up,down = (bar.high,bar.low) if s==1 else (bar.low,bar.high)
            if s*(up-levels['hit'])>=-1e-12: times.setdefault('hit',k)
            if s*(up-fixed)>=0: times.setdefault('static',k)
            if s*(up-levels['other'])>=-1e-12: times.setdefault('other',k)
            for key in ('mirror0','mirror15'):
                if key in levels and s*(down-levels[key])<=1e-12: times.setdefault(key,k)
            if 'hit' not in times and k<=175:
                mae = max(mae,s*(p-down)/u)
            crossing = s*(bar.close-levels['hit'])>=-1e-12
            if crossing and was: times.setdefault('confirm',k)
            was,last = crossing,bar.close
            if r.selected:
                chart = paths[str(int(r.id))]
                for key,val in [('ema',levels['hit']),('ema15',levels['other']),('close',last),('worst',down),('best',up)]:
                    assert abs(chart[key][k]-s*(val-p)/u)<1e-5
        for tag in ('hit','static','other','confirm','mirror0','mirror15'):
            v = times.get(tag)
            assert equal(getattr(r,tag),v if v and v<=175 else None),(a['aid'],tag,v)
            if r.selected and 'mirror' not in tag: assert equal(getattr(r,'full'+tag),v)
        assert abs(mae-r.mae)<1e-7
        if r.selected:
            ranges = []
            for d in range(1,29):
                t = r.t-pd.Timedelta(days=d)
                sample = base.loc[t:t+pd.Timedelta(minutes=175)]
                if len(sample)==176:
                    q = sample.close.iloc[0]
                    ranges.extend([max(0,sample.high.iloc[1:].max()-q),max(0,q-sample.low.iloc[1:].min())])
            assert len(ranges)==40 and math.isclose(pd.Series(ranges).median()/u,r.scale)
    reg = x[x.record.isin(['tiempo','ema']) & (x.minutes<=175)]
    assert (reg.arrived==reg.record.eq('ema')).all()
    y = reg[reg.record=='ema']
    assert (y.hit==y.minutes).all() and y.diff_price.max()<.07
    print('Reconstrucción',len(x),'trayectorias y',len(paths),'gráficos')
    print('Motor en plazo',len(reg),'toques',len(y),'error máximo en pips',y.diff_price.max())
    print('Pendientes a 15',x.hit.fillna(176).gt(15).sum(),x.pending15.sum())
    print('Extensiones de registros fuera de 175')
    print(pd.crosstab(x.record,x.minutes.gt(175)))

if __name__=='__main__':
    main()
