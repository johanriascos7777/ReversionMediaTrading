"""Control secundario. Impide adelantar la referencia al procesamiento de la señal."""
from estudio import *
from contrastes import ci
def enrich(d,frames):
    more=[]
    for a in d.itertuples():
        r={};more.append(r)
        if not a.ancla_ok:continue
        t=a.t0;y=1 if a.direction=='BUY' else -1; pip=.01 if 'JPY' in a.symbol else .0001
        f=frames[a.symbol]
        past=f.loc[t-60*MIN:t].close.values
        if len(past)==61:
            x=np.diff(past)/pip
            vol=lambda v:np.sqrt(np.mean(v*v))
            p=(x[-30:]>0).mean()
            r.update(vol15=vol(x[-15:]),acel=vol(x[-10:])/max(1e-5,vol(x[:50])),
               concentracion=1-np.pi/2*np.sum(np.abs(x[1:]*x[:-1]))/max(1e-10,x@x),
               autocorr=np.corrcoef(x[1:],x[:-1])[0,1],ritmo=y*(sum(x[-5:])-sum(x[-10:-5]))/a.atr_pips,
               entropia=-sum(t1*np.log2(t1) for t1 in (p,1-p) if t1))
            if 'JPY' not in a.symbol:
                oth=[np.diff(b.loc[t-60*MIN:t].close.values) for s,b in frames.items() if s!=a.symbol and 'JPY' not in s]
                if all(len(v)==60 and vol(v)>0 for v in oth):r['comun']=np.mean([vol(v[-15:])/vol(v) for v in oth])
        if a.m1_contiguos<30 or not np.isfinite(a.procesamiento_s): continue
        k=int(np.ceil(a.procesamiento_s/60))
        if not 0<=k<=20:continue
        f=f.loc[t+MIN:t+30*MIN]
        path=np.r_[0,y*(f.close.values-a.price)/pip]
        def verdict(k):
            return int(pair(path[k+1:k+11]-path[k]-1) is not None)
        r['disp_min']=k;r['disp_ok']=verdict(k)
        r['antes_proceso']=int(pair(path[1:1+int(np.floor(a.procesamiento_s/60))]-1) is not None)
        if k<=10:assert r['disp_ok']==a.proceso_ok10
        for tag,c in [('ema',a.post_ema_min),('zona',a.post_zona_min)]:
            if pd.isna(c):continue
            j=max(k,int(c))
            r[tag+'_disp_min']=j;r[tag+'_disp_ok']=verdict(j)
    extras=pd.DataFrame(more)
    d=pd.concat([d.drop(columns=extras.columns,errors='ignore'),extras],axis=1)
    return d
def main():
    d=pd.read_csv(D/'episodios.csv',parse_dates=['t0'])
    d=enrich(d,{s:read_td(s) for s in d.symbol.unique()})
    d.to_csv(D/'episodios.csv',index=False,float_format='%.12g')
    z=d[~d.duplicada&d.disp_ok.notna()]
    print('anterior al procesamiento',len(z),z.antes_proceso.sum(),z.disp_ok.sum())
    out=[]
    for col in ['ema','zona']:
        for tag,q in [('todos',z),('dic_sin_ejemplos',z[(z.t0.dt.month==12)&(z.t0.dt.day<10)])]:
            s=q.dropna(subset=[col+'_disp_ok']);a=s.disp_ok;b=s[col+'_disp_ok']
            dias,l,h=ci(q,q[col+'_disp_ok'].fillna(0)-q.disp_ok)
            out.append(dict(muestra=tag,condicion=col,n=len(q),base=q.disp_ok.sum(),acepta=len(s),
             misma_referencia=(s.disp_min==s[col+'_disp_min']).sum(),base_sel=a.sum(),alt=b.sum(),
             fuera=q.disp_ok.sum()-a.sum(),perdidas=((a==1)&(b==0)).sum(),nuevas=((a==0)&(b==1)).sum(),
             delta=(b.sum()-q.disp_ok.sum())/len(q),dias=dias,li=l,ls=h))
    o=pd.DataFrame(out);print(o.round(3).to_string(index=False))
    print(d[d.alert_id.isin([272,274,275])][['alert_id','disp_min','disp_ok','antes_proceso','ema_disp_min','zona_disp_min','autocorr','vol15']].to_string(index=False))
    o.to_csv(R/'disponibilidad.csv',index=False,float_format='%.7g')
if __name__=='__main__':main()
