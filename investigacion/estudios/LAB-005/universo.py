"""Inicios potenciales. Estudio descriptivo, sin ejecutar el motor."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'LAB-004'))
from actividad import bars, D, SYM, estimates, tf, MIN, np, pd
def run(year,sym,x4):
 f=bars(sym,year);ix=f.index
 c=f.close.to_numpy()*1e4
 e=f.close.ewm(span=100,adjust=False).mean().to_numpy()*1e4
 g=tf(f,5).reindex(ix-MIN,method='ffill')
 h=tf(f,15).reindex(ix-MIN,method='ffill')
 a=g.atr.to_numpy()*1e4;b=g.ema.to_numpy()*1e4;m=h.ema.to_numpy()*1e4
 s=np.sign(b-c)
 fan=((b-e)*s>0)&((m-b)*s>0)&(s*(b-c)>=4)
 z=(b-c)/np.maximum(a,1e-10)
 stretch=s*z>=3
 init=fan&stretch&((e-c)*s>0)
 # Se elige el evento antes de examinar la cobertura futura.
 past=np.zeros(len(c),bool);past[180:]=(ix[180:]-ix[:-180])==180*MIN
 past[:4501]=False
 cont=past.copy();cont[:-70]&=(ix[70:]-ix[:-70])==70*MIN;cont[-70:]=False
 ids=[];prev=None
 for i in np.flatnonzero(past&init):
  if prev is None or ix[i]>prev+90*MIN:
   ids.append(i);prev=ix[i]
 week=ix.to_period('W-SUN').asi8
 grp=week*24+ix.hour
 idx=np.flatnonzero(cont)
 pools=pd.Series(idx).groupby(grp[idx]).apply(lambda v:v.to_numpy()).to_dict()
 def stats(i,y):
  p=y*(c[i+1:i+71]-c[i])
  hit=np.flatnonzero(abs(p[:60])>=a[i])
  return (int(np.sign(p[hit[0]])) if len(hit) else 0,ok(p))
 def ok(p):
  u=p[:10]>1+1e-9
  return int(np.any(u[:-1]&u[1:]))
 rows=[]
 for i in ids:
  r={'year':year,'symbol':sym,'t0':ix[i],'lado':int(s[i]),'atr':a[i],'completa':int(cont[i])}
  rows.append(r)
  if not cont[i]:continue
  y=s[i];r['primero'],r['temprana']=stats(i,y)
  pool=pools[grp[i]];pool=pool[abs(pool-i)>70]
  if len(pool):
   k=pool[np.argmin(abs(a[pool]-a[i]))]
   r['control']=ix[k];r['atr_control']=a[k];r['primero_control'],r['temprana_control']=stats(k,y)
  j=np.arange(i+1,i+61)
  q=fan[j]&(s[j]==y)&((c[j]-e[j])*y>0)&((c[j-1]-e[j-1])*y<0)
  if np.max(z[i+1:i+61]*y)<3:q[-1]=False
  r['cruce']=int(q.any())
  if q.any():
   k=j[q][0];r['espera']=k-i;r['x4']=int((ix[k],sym,'BUY' if y==1 else 'SELL') in x4)
   r['adverso']=int(min(y*(c[i:k+1]-c[i]))<=-a[i])
   r['favorable']=int(max(y*(c[i:k+1]-c[i]))>=a[i])
   r['consumo_atr']=y*(c[k]-c[i])/a[i]
   r['posterior']=ok(y*(c[k+1:k+11]-c[k]))
 return pd.DataFrame(rows)
def main():
 x4=set(pd.read_csv(D/'x4.csv',parse_dates=['t0'])[['t0','symbol','direction']].itertuples(index=False,name=None))
 u=pd.concat([run(y,s,x4) for y in (2025,2026) for s in SYM],ignore_index=True)
 u.to_csv(D/'inicios.csv',index=False)
 out=[]
 for (year,sym),g in [*list(u.groupby(['year','symbol'])),* [((y,'todos'),v) for y,v in u.groupby('year')]]:
  w=g[g.completa==1];p=w.dropna(subset=['control']);q=w[w.cruce==1]
  val,lo,hi,_,B=estimates(p,[(p.primero-p.primero_control).values],[np.ones(len(p))])
  out.append(dict(year=year,symbol=sym,inicios=len(g),validos=len(w),pares=len(p),reusos=p.duplicated(['symbol','control']).sum(),
     error_atr_p90=(p.atr_control/p.atr-1).abs().quantile(.9),favor=(p.primero==1).sum(),contra=(p.primero==-1).sum(),
     control_favor=(p.primero_control==1).sum(),control_contra=(p.primero_control==-1).sum(),
     delta=val,li=lo,ls=hi,semanas=B,cruce=len(q),x4=q.x4.sum(),espera=q.espera.median(),extension=q.adverso.sum(),
     ya_avanzado=q.favorable.sum(),consumo_med=q.consumo_atr.median(),primaria=w.temprana.sum(),
     inicial_selec=q.temprana.sum(),despues=q.posterior.sum()))
 o=pd.DataFrame(out);o.to_csv(R/'etapas.csv',index=False,float_format='%.7g')
 print(o.round(4).to_string(index=False))
if __name__=='__main__':main()
