"""LAB-003 offline. Requiere corte.cjs, mercado.cjs y ejecucion/audita.cjs."""
from pathlib import Path
import json, hashlib, gzip, os
import pandas as pd
import numpy as np
from datetime import timedelta

D=Path('investigacion/datos-privados/LAB-003')
R=Path(__file__).resolve().parent
MIN=pd.Timedelta(minutes=1)
CUT=pd.Timestamp('2026-12-14 06:02:00')
N=np.nan
def openfx(idx):
    ny=idx.tz_localize('UTC').tz_convert('America/New_York')
    d,h=ny.weekday,ny.hour
    return ~(((d==4)&(h>=17))|(d==5)|((d==6)&(h<17)))
def read_td(sym,ext=False):
    src=sorted((D/'td').glob(sym.replace('/','')+'_*.json'))
    if ext:src+=sorted((D/'ext297/td').glob(sym.replace('/','')+'_*.json'))
    if not src:return None
    df=pd.DataFrame([v for f in src for v in json.loads(f.read_text())['values']])
    df.index=pd.to_datetime(df.datetime)+MIN
    df=df[['open','high','low','close']].astype(float).sort_index()
    assert df.index.is_unique and df.notna().all().all()
    assert (df.high>=df[['open','close']].max(axis=1)).all() and (df.low<=df[['open','close']].min(axis=1)).all()
    return df.loc[(df.index<=CUT)&openfx(df.index-MIN)]
def tf(df,f):
    g=df.resample(str(f)+'min',label='right',closed='right').agg({'open':'first','high':'max','low':'min','close':'last'})
    g=g[df.close.resample(str(f)+'min',label='right',closed='right').count()==f].copy()
    g['ema']=g.close.ewm(span=100,adjust=False).mean()
    g['e50']=g.close.ewm(span=50,adjust=False).mean()
    prev=g.close.shift()
    g['atr']=pd.concat([g.high-g.low,(g.high-prev).abs(),(g.low-prev).abs()],axis=1).max(axis=1).ewm(alpha=1/14,adjust=False).mean()
    return g
def first(ok):
    a=np.flatnonzero(ok)
    return int(a[0]) if len(a) else None
def pair(a):
    b=a>1e-9
    k=first(b[1:]&b[:-1])
    return None if k is None else k+2
def v(x):return N if x is None else x
def runmax(b):return max(np.diff(np.r_[-1,np.flatnonzero(~b),len(b)])-1)
def grade(move,cost,atr,cons):
    if len(move)<30 or not np.isfinite(cost):return 'Indeterminada'
    x=move[:30]-cost;k=pair(x)
    if k is not None:
        return 'Oportuna' if k<=10 and max(0,-min(x[:k]))<=atr else 'Prematura'
    if not np.isfinite(cons):return 'Indeterminada'
    return 'Tardía' if cons>=1 else 'Baja calidad'
def evaluate(a,df,g,h,spread):
    t=pd.Timestamp(a['t0']); pip=.01 if 'JPY' in a['symbol'] else .0001
    s=1 if a['direction']=='BUY' else -1
    ref=float(a['price']);atr=float(a['atr5'])/pip;room=float(a['room'])
    assert abs((pd.Timestamp(a['deadline']).tz_convert(None)-t)/MIN-175)<.01
    f=df.reindex(pd.date_range(t-180*MIN,t+175*MIN,freq='min'))
    i=180; close=f.close.values; hi=f.high.values;lo=f.low.values
    def pre(n):return np.isfinite(close[i-n:i+1]).all()
    before=g.loc[:t];macro=h.loc[:t]
    # Últimas velas de marcos mayores que ya podía conocer el motor antes de cerrar M1
    bg=g.loc[:t-MIN];bh=h.loc[:t-MIN]
    sig=close[i]
    e1=df.e1.get(t,N);e50=df.e50.get(t,N)
    err=abs(sig-ref)/pip
    align=np.isfinite(err) and err<=1+1e-8
    tail=first(~np.isfinite(close[i+1:]))
    n=175 if tail is None else tail
    move=(close[i+1:i+1+n]-ref)*s/pip
    x=move-1
    day=t.hour
    ptime=pd.Timestamp(a['proceso'])
    lag=(ptime-t).total_seconds()
    r=dict(**a,atr_pips=atr,sesion='Asia' if day<8 or day>=23 else ('Europa' if day<12 else 'América'),
      t0_cot=str(t-300*MIN),procesamiento_s=lag,delta_t0_pips=err,ancla_ok=int(align),m1_contiguos=n,
      elasticidad=room/atr,extension_3h=abs(ref-float(a['extreme']))/pip,
      apertura_abanico=abs(float(a['ema5'])-float(a['ema15']))/pip/atr,
      distancia_ema1=(ref-float(a['ema1']))*s/pip,dist50=(sig-e50)*s/pip/atr,
      edad_extremo=N,consumido=N,pendiente5=N,mom5=N,eficiencia15=N,mecha=N,cruces30=N,ruptura=N,caja=N,
      caja_inferior=N,caja_superior=N,reingreso_t0=N,post_zona_min=N,post_retest_min=N,post_ema_min=N)
    fullpast=pre(180) and len(bg)>=100 and len(bh)>=100
    for lab,gp in [('5',bg),('15',bh)]:
        if len(gp)>=100:
            r['pendiente'+lab]=s*(gp.ema.iloc[-1]-gp.ema.iloc[-7])/pip/atr
            r['err_ema'+lab+'_pips']=abs(gp.ema.iloc[-1]-float(a['ema'+lab]))/pip
            r['dist50_'+lab]=(sig-gp.e50.iloc[-1])*s/pip/atr
    r['err_ema1_pips']=abs(e1-float(a['ema1']))/pip
    if pre(10):
        r['consumido']=max(0,np.max((sig-close[i-10:i])*s))/(room*pip)
    if pre(60):
        past=close[i-60:i+1]
        r['edad_extremo']=int(np.argmin(s*past[::-1]))
        r['mom5']=s*(sig-close[i-5])/pip/atr
        r['eficiencia15']=s*(sig-close[i-15])/max(1e-12,abs(np.diff(past[-16:])).sum())
        r['mecha']=((min(f.open.iloc[i],sig)-lo[i]) if s>0 else (hi[i]-max(f.open.iloc[i],sig)))/max(1e-12,hi[i]-lo[i])
        z=(f.close-f.e1).values[i-30:i+1]
        r['cruces30']=int((z[1:]*z[:-1]<0).sum())
        r['max_impulso_atr']=float(np.max(-s*np.diff(past))/pip/atr)
    # Caja congelada una hora antes de la señal, ATR conocido entonces.
    m=t.floor('5min')-60*MIN
    box=g.reindex(pd.date_range(end=m,periods=24,freq='5min'))
    if box.close.notna().all() and pre(int((t-m)/MIN)):
        l,u=box.low.min(),box.high.max()
        r['caja_inferior']=l;r['caja_superior']=u
        width=(u-l)/box.atr.iloc[-1];eff=abs(box.close.iloc[-1]-box.open.iloc[0])/max(1e-12,np.abs(np.diff(np.r_[box.open.iloc[0],box.close])).sum())
        r['caja_ancho_atr']=width;r['caja_eficiencia']=eff
        r['caja']=int(2<=width<=8 and eff<.5)
        seq=df.loc[m+MIN:t].close
        edge=l if s>0 else u
        r['ruptura']=int(((seq-edge)*s<0).any())
        r['reingreso_t0']=int(r['ruptura'] and l<=sig<=u)
        r['dist_borde_pips']=s*(sig-edge)/pip
        if r['caja'] and r['ruptura'] and align:
            for k in range(1,min(n,10)+1):
                b=f.iloc[i+k]
                if l<=b.close<=u and s*(b.close-b.e1)>0:
                    r['post_zona_min']=k;break
            if pd.notna(r['post_zona_min']):
                for j in range(k+1,min(n,30)+1):
                    b=f.iloc[i+j]
                    if b.low<=edge<=b.high and s*(b.close-edge)>0:
                        r['post_retest_min']=j;break
    nvalid=n if align else 0
    r['cobertura']='Completa' if fullpast and nvalid==175 and pd.notna(r['caja']) else ('Parcial' if align else 'Indeterminada')
    r['motivo']='ancla ausente o desviada' if not align else ('fin de corte' if n<175 and t+175*MIN>CUT else 'hueco o cierre FX' if n<175 else 'historia incompleta' if r['cobertura']=='Parcial' else 'contexto y ventana M1')
    for key,cost in [('clase',1),('clase_c0',0),('clase_c2',2),('clase_mediana',spread)]:
        r[key]=grade(move[:nvalid],cost,atr,r['consumido'])
    r['coste_mediana_par']=spread
    r['ia_delay_s']=(pd.Timestamp(a['ia_guardada']).tz_convert(None)-t).total_seconds() if a['ia_guardada'] else N
    r['ia_en_t0']=int(r['ia_delay_s']<=0) if a['ia_guardada'] else N
    if nvalid:
        ema=f.e1.values[i:i+n+1]
        mask=(close[i:i+n+1]-ema)*s>0
        k=first(mask[:10]&mask[1:11]) if n>=10 else None
        r['post_ema_min']=N if k is None else k+1
        for j in [1,2,5,10,15,30,60,175]:
            r['neto_'+str(j)]=x[j-1] if n>=j else N
        for horizon in (10,30,175):
            if n<horizon:continue
            y=x[:horizon]; k=pair(y);j=first(y>1e-9);sl=str(horizon)
            r.update({k1+'_'+sl:val for k1,val in dict(verde_min=N if j is None else j+1,persist_min=v(k),persist=int(k is not None),
              mae_preverde=N if j is None else max(0,-min(y[:j],default=0)),mae_persist=N if k is None else max(0,-min(y[:k])),mae=max(0,-y.min()),
              mejor=y.max(),min_mejor=int(y.argmax()+1),positivos=int((y>1e-9).sum()),racha=runmax(y>1e-9)).items()})
            z=s*((lo if s>0 else hi)[i+1:i+1+horizon]-ref)/pip-1
            r['mae_intravela_'+sl]=max(0,-z.min())
            r['mfe_intravela_'+sl]=max(0,max(s*((hi if s>0 else lo)[i+1:i+1+horizon]-ref)/pip-1))
        if n>=30:
            for tag,delay in [('base',0),('fija',2),('ema',r['post_ema_min']),('zona',r['post_zona_min']),('nueva', r['post_zona_min'] if r['reingreso_t0']==0 and r.get('dist_borde_pips',1)<0 else N),('proceso',np.ceil(lag/60))]:
                if pd.isna(delay) or not 0<=delay<=10:continue
                k=int(delay);used=0 if not k else move[k-1]
                y=x[k:30]-used
                r[tag+'_gastado']=used
                r[tag+'_ok10']=int(pair(y[:10]) is not None)
                r[tag+'_ok30']=int(pair(y) is not None)
                r[tag+'_mae10']=max(0,-min(y[:10]))
                r[tag+'_previo']=int(pair(x[:k]) is not None)
    return r
def cohort():
    rows=json.loads((D/'alertas.json').read_text())
    ej=pd.read_csv(D/'ejecucion.csv')
    pos=ej.merge(pd.DataFrame(rows)[['alert_id','symbol']],validate='one_to_one')
    spreads=pos[pos.ej_estado=='closed'].groupby('symbol').ej_spread_pips.median()
    out=[]
    for sym in sorted(spreads.index):
        df=read_td(sym)
        if df is None:continue
        df['e1']=df.close.ewm(span=100,adjust=False).mean()
        df['e50']=df.close.ewm(span=50,adjust=False).mean()
        g=tf(df,5);h=tf(df,15)
        for a in rows:
            if sym==a['symbol']:
                out.append(evaluate(a,df,g,h,spreads[sym]))
    data=pd.DataFrame(out).sort_values('alert_id')
    print(pd.crosstab(data.symbol,data.cobertura))
    print(pd.crosstab(data.symbol,data.clase))
    print(data[data.alert_id.isin([272,274,275])][['alert_id','t0','clase','delta_t0_pips','edad_extremo','consumido','caja','ruptura','caja_inferior','caja_superior','post_zona_min','persist_min_30','mejor_30','mae_30']].to_string(index=False))
    if len(data)==len(rows) and '--final' in __import__('sys').argv:
        assert len(data)==len(ej)==data.alert_id.nunique()
        data.to_csv(D/'mercado.csv',index=False)
        data.merge(ej,validate='one_to_one',on='alert_id').to_csv(D/'episodios.csv',index=False)
        (D/'fuentes.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in [D/'alertas.json',D/'ejecucion.csv',*sorted((D/'td').glob('*.json'))]))
if __name__=='__main__':cohort()
