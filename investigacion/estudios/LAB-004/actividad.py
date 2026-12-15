"""LAB-004. Requiere numpy, pandas y scipy. Sin conexiones externas."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
from scipy.stats import t as tdist
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'LAB-003'))
from estudio import D, MIN, read_td, openfx, tf
SYM=['EUR/USD','GBP/USD','EUR/GBP']
P=['atr','vol15','acel','concentracion','autocorr','ritmo','deriva','entropia','comun']
def bars(s,y):
    b=s.replace('/','')
    if y==2026 and b=='EURUSD':fn=Path.home()/'Johan/GitHub/django-trading/data/raw/EURUSD_1min_20260101_20261110.csv'
    else:
        suffix='' if y==2026 else ('_full_clean' if b=='GBPUSD' else '_clean')
        fn=D.parent/f'{b}_1min_{y}{suffix}.csv'
    df=pd.read_csv(fn,index_col='datetime',parse_dates=True)
    df=df[openfx(df.index)].copy()
    df.index+=MIN
    assert df.index.is_monotonic_increasing and df.index.is_unique
    return df
def features(sym,draw,frames,period):
    df=frames[sym]
    t=pd.DatetimeIndex(draw.t0)
    idx=df.index.get_indexer(t)
    keep=(idx>=60)&(idx+10<len(df))
    keep[keep]&=(df.index[idx[keep]+10]-df.index[idx[keep]-60]==70*MIN)
    n=draw.loc[keep].copy()
    t=t[keep];idx=idx[keep]
    assert not n.empty
    px=df.close.values[idx[:,None]+np.arange(-60,11)]
    p0=n.price.to_numpy(float)
    side=np.where(n.direction=='BUY',1,-1)
    if period!='registrada':assert abs(px[:,60]-p0).max()<1e-7
    r=np.diff(px[:,:61],axis=1)*1e4
    path=side[:,None]*(px[:,61:]-p0[:,None])*1e4
    g=tf(df,5)
    # Usar M5 hasta la vela ya cerrada antes de t0. No proyectar el próximo cierre.
    when=t-MIN
    hist=g.reindex(when,method='ffill')
    n['atr']=hist.atr.values*1e4
    n['deriva']=side*(hist.ema.values-g.ema.shift(6).reindex(when,method='ffill').values)*1e4/n.atr
    n['vol15']=np.sqrt(np.mean(r[:,-15:]**2,axis=1))
    n['acel']=np.sqrt(np.mean(r[:,-10:]**2,axis=1)/np.maximum(1e-10,np.mean(r[:,:50]**2,axis=1)))
    n['concentracion']=1-(np.pi/2)*np.abs(r[:,:-1]*r[:,1:]).sum(axis=1)/np.maximum(1e-10,(r*r).sum(axis=1))
    a,b=r[:,:-1],r[:,1:]
    a=a-a.mean(axis=1)[:,None];b=b-b.mean(axis=1)[:,None]
    n['autocorr']=(a*b).sum(axis=1)/np.maximum(1e-10,np.sqrt((a*a).sum(axis=1)*(b*b).sum(axis=1)))
    n['ritmo']=side*(r[:,-5:].sum(axis=1)-r[:,-10:-5].sum(axis=1))/n.atr
    pos=np.mean(r[:,-30:]>0,axis=1)
    n['entropia']=-sum(z*np.log2(np.clip(z,1e-10,None)) for z in (pos,1-pos))
    others=[]
    for k,v in frames.items():
        if k==sym:continue
        u=v.close.diff().pow(2)
        rel=np.sqrt(u.rolling(15).mean()/u.rolling(60).mean())
        rel[(v.index-v.index.to_series().shift(60))!=60*MIN]=np.nan
        others.append(rel.reindex(t).values)
    n['comun']=np.mean(others,axis=0)
    n['periodo']=period
    for tag,c in [('pip',1.),('atr25',n.atr.values[:,None]*.25)]:
        for way,sg in [('a',1),('b',-1)]:
            ok=path*sg>c+1e-9
            pair=ok[:,1:]&ok[:,:-1]
            n[tag+way]=pair.any(axis=1).astype(int)
            n[tag+way+'_t']=np.where(pair.any(axis=1),pair.argmax(axis=1)+2,99)
        n[tag+'saldo']=n[tag+'a']-n[tag+'b']
        n[tag+'primero']=np.where((n[tag+'a']+n[tag+'b'])==0,np.nan,(n[tag+'a_t']<n[tag+'b_t']).astype(int))
    return n
def estimates(z,nums,dens,unit='semana'):
    # Delta de razones. Inferencia t agrupada aproximada y bootstrap pareado de bloques.
    block=z.t0.dt.to_period('W-SUN' if unit=='semana' else 'D')
    a=pd.DataFrame(np.column_stack(nums+dens)).groupby(block.to_numpy()).sum().to_numpy()
    m=len(nums);B=len(a)
    def fn(v):
        return (v[...,:m]/np.where(v[...,m:]>0,v[...,m:],np.nan)*([1,-1][:m])).sum(axis=-1)
    vals=a.sum(axis=0)
    theta=fn(vals)
    if B<3:return (theta,np.nan,np.nan,np.nan,B)
    means=vals[:m]/vals[m:]
    resid=(a[:,:m]-a[:,m:]*means)/vals[m:]
    se=np.sqrt((resid.dot([1,-1][:m])**2).sum()*B/(B-1))
    p=2*tdist.sf(abs(theta/se),B-1) if se else np.nan
    rng=np.random.default_rng(31415)
    sample=fn(rng.multinomial(B,[1/B]*B,size=5000)@a)
    return (theta,*np.nanquantile(sample,[.025,.975]),p,B)
def fit(z,x,ind,y):
    a=x[ind]; u=a.mean(0); sd=np.maximum(a.std(0),1e-8)
    def reg(k):
        X=np.column_stack([np.ones(len(x)),(x[:,:k]-u[:k])/sd[:k]])
        A=X[ind]
        def loss(b):
            out=A@b
            penalty=5*np.r_[0,b[1:]]
            return np.logaddexp(0,out).sum()-out@y[ind]+b@penalty/2,A.T@(expit(out)-y[ind])+penalty
        result=minimize(loss,np.zeros(k+1),jac=True,method='L-BFGS-B')
        assert result.success
        return expit(X@result.x)
    return reg(5),reg(x.shape[1])
def evaluate(data):
    summaries=[]; tests=[]; models=[]
    data=data.copy()
    for field in P:
        med=data[data.periodo=='2025'].groupby('symbol')[field].median()
        data[field+'_hi']=data[field]>data.symbol.map(med)
    for per,z in data.groupby('periodo'):
        for tag in ['pip','atr25']:
            for name,k in [('todos',z),('ATR alto',z[z.atr_hi]),('ATR bajo',z[~z.atr_hi])]:
                a,b=k[tag+'a'].values,k[tag+'b'].values
                theta,lo,hi,p,B=estimates(k,[a-b],[np.ones(len(k))])
                summaries.append(dict(periodo=per,coste=tag,grupo=name,n=len(k),favor=a.sum(),espejo=b.sum(),ambos=(a*b).sum(),
                   ninguno=((1-a)*(1-b)).sum(),saldo=theta,li=lo,ls=hi,bloques=B))
        for field in P:
            k=z[z[field].notna()]
            group=k[field+'_hi'].to_numpy(float)
            for label in ['pipa','pipsaldo']:
                y=k[label].values
                theta,lo,hi,p,B=estimates(k,[y*group,y*(1-group)],[group,1-group])
                tests.append(dict(periodo=per,rasgo=field,metrica=label,n=len(k),altos=int(group.sum()),delta=theta,li=lo,ls=hi,p=p,bloques=B))
    out=pd.DataFrame(tests)
    ix=out[out.periodo=='2026'].sort_values('p').index
    out.loc[ix,'holm']=np.minimum(1,np.maximum.accumulate(out.loc[ix,'p'].values*np.arange(len(ix),0,-1)))
    for outcome in ['pipa','pipprimero']:
        z=data.dropna(subset=P+[outcome]).copy()
        hh=(z.t0.dt.hour+z.t0.dt.minute/60)*np.pi/12
        x=np.column_stack([1/z.atr,np.sin(hh),np.cos(hh),z.symbol==SYM[0],z.symbol==SYM[1],z[P[1:]].values]).astype(float)
        ix=(z.periodo=='2025').to_numpy()
        y=z[outcome].values
        base,aug=fit(z,x,ix,y)
        for per in sorted(set(z.periodo)-{'2025'}):
            j=(z.periodo==per).values
            a=(base[j]-y[j])**2;b=(aug[j]-y[j])**2
            delta,lo,hi,p,B=estimates(z[j],[b-a],[np.ones(j.sum())])
            models.append(dict(objetivo=outcome,periodo=per,train=ix.sum(),n=j.sum(),base=a.mean(),ampliado=b.mean(),delta=delta,li=lo,ls=hi,bloques=B))
    for name,res in [('tasas',pd.DataFrame(summaries)),('familias',out),('modelos',pd.DataFrame(models))]:
        res.to_csv(R/(name+'.csv'),index=False,float_format='%.7f')
        if name=='familias':res=res[res.periodo=='2026'].sort_values('p').head(7)
        print(res.round(4).to_string(index=False))
def main():
    parts=[]
    raw=pd.read_csv(D/'x4.csv',parse_dates=['t0'])
    for y in (2025,2026):
        frames={s:bars(s,y) for s in SYM}
        for s in SYM:parts.append(features(s,raw[(raw.symbol==s)&(raw.year==y)],frames,str(y)))
    if '--registrada' in sys.argv:
        obs=pd.read_csv(D/'mercado.csv',parse_dates=['t0']).drop_duplicates(['symbol','direction','t0'])
        obs=obs[(obs.ancla_ok==1)&~obs.t0.dt.strftime('%Y-%m-%d').isin(['2026-12-10','2026-12-11'])]
        frames={s:read_td(s) for s in SYM}
        for s in SYM:parts.append(features(s,obs.loc[obs.symbol==s,raw.columns.drop('year')],frames,'registrada'))
    data=pd.concat(parts,ignore_index=True)
    data.to_csv(D/'actividad.csv',index=False)
    evaluate(data)
if __name__=='__main__': main()
