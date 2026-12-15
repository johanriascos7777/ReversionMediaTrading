"""Comparaciones offline, desde la raíz del repositorio."""
import numpy as np, pandas as pd, json, gzip, hashlib
from pathlib import Path
from estudio import D,R,MIN,pair,read_td
def ci(g,delta):
    a=pd.DataFrame({'d':g.t0.dt.date,'z':delta}).groupby('d').z.agg(['sum','count']).to_numpy()
    if len(a)<3:return [len(a),np.nan,np.nan]
    v=np.random.default_rng(305).multinomial(len(a),[1/len(a)]*len(a),size=5000)@a
    return [len(a),*np.quantile(v[:,0]/v[:,1],[.025,.975])]
def test(df):
    out=[]
    z=df[df.base_ok30.notna()].copy()
    for span,sub in [('total',z),('nov',z[z.t0.dt.month==11]),('dic_sin_ejemplos',z[(z.t0.dt.month==12)&(z.t0.dt.day<10)])]:
        for tag in ('fija','ema','zona','nueva','proceso'):
            for h in ('10','30'):
                col='_ok'+h
                if tag+col not in sub: continue
                q=sub[sub[tag+col].notna()]
                if q.empty:continue
                x=q['base'+col]; y=q[tag+col];u=sub['base'+col]
                a,b,c=ci(sub,sub[tag+col].fillna(0)-u)
                out.append(dict(periodo=span,regla=tag,ventana=h,n=len(sub),acepta=len(q),base=int(u.sum()),
                base_selec=int(x.sum()),alternativa=int(y.sum()),fija_selec=int(q['fija'+col].sum()),solo_base=int(((x==1)&(y==0)).sum()),
                solo_alt=int(((x==0)&(y==1)).sum()),sin_confirmar_buenas=int(u.sum()-x.sum()),
                ya_ocurrio=int(q[tag+'_previo'].sum()),pips_consumidos=q[tag+'_gastado'].median(),
                mae10_p90_base=q.base_mae10.quantile(.9),mae10_p90=q[tag+'_mae10'].quantile(.9),
                delta_total=(y.sum()-u.sum())/len(sub),dias=a,li=b,ls=c))
    a=pd.DataFrame(out);a.to_csv(R/'confirmaciones.csv',index=False,float_format='%.6g')
    print(a[a.periodo=='total'].round(3).to_string(index=False))
def capital(df):
    # El almacén local usa epoch de apertura UTC y bc/ac de cierre.
    # Las entradas simuladas al cierre no son precios de ejecución.
    loads=[]; joined=[]
    for sym,g in df.groupby('symbol'):
        pip=.01 if 'JPY' in sym else .0001
        v=[]
        for path in sorted((Path.home()/'.cache/day-trader'/sym.replace('/','')/'1m').glob('2026-11-*.json.gz')):
            if path.name[:10]<'2026-11-12':continue
            v.extend(json.load(gzip.open(path)))
            loads.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path.relative_to(Path.home())))
        if not v:continue
        raw=pd.DataFrame(v);raw.index=pd.to_datetime(raw.t,unit='s')+MIN
        assert raw.index.is_unique and (raw.ac>=raw.bc).all()
        for a in g.itertuples():
            f=raw.reindex(pd.date_range(a.t0,periods=31,freq='min'))
            if f.bc.isna().any() or f.ac.isna().any():continue
            bid,ask=f.bc.to_numpy(),f.ac.to_numpy()
            pnl=((bid[1:]-ask[0]) if a.direction=='BUY' else (bid[0]-ask[1:]))/pip
            delta=((ask[0]+bid[0])/2-a.price)/pip
            mid=(ask+bid)/2
            fixed=(mid[1:]-mid[0])*(1 if a.direction=='BUY' else -1)/pip-1
            joined.append(dict(alert_id=a.alert_id,cap_ancla_delta=delta,cap_spread=(ask[0]-bid[0])/pip,
                cap_10=int(pair(pnl[:10]) is not None),cap_30=int(pair(pnl) is not None),
                cap_1pip10=int(pair(fixed[:10]) is not None),cap_1pip30=int(pair(fixed) is not None)))
    (D/'capital.sha256').write_text('\n'.join(loads)+'\n')
    if not joined:return df
    return df.merge(pd.DataFrame(joined),how='left',on='alert_id',validate='one_to_one')
def run():
    a=pd.read_csv(D/'mercado.csv',parse_dates=['t0'])
    ej=pd.read_csv(D/'ejecucion.csv')
    a=capital(a.merge(ej,validate='one_to_one',on='alert_id')).copy()
    a['duplicada']=a.duplicated(['t0','symbol','direction'])
    a.to_csv(D/'episodios.csv',index=False,float_format='%.12g')
    print(pd.crosstab(a.clase,a.ej_estado,margins=True))
    print(pd.crosstab(a.cobertura,a.clase,margins=True))
    print(a.groupby('symbol')[['delta_t0_pips','err_ema1_pips','err_ema5_pips','err_ema15_pips','procesamiento_s','ej_spread_pips']].median().round(3))
    z=a[~a.duplicada]
    test(z)
    comp=z[z.base_ok30.notna()&z.cap_10.notna()]
    for group in [comp,comp[comp.cap_ancla_delta.abs()<=1]]:
        print('bid ask',len(group),group[['cap_10','cap_30','cap_1pip10','cap_1pip30','base_ok10','base_ok30']].sum().to_dict(), 'acuerdo10',int((group.cap_10==group.base_ok10).sum()))
    out=[]
    for tag,b in [('filas',a),('unicos',z),('ancla_02',z[z.delta_t0_pips<=.20000001])]:
        for label in ['clase','clase_c0','clase_c2','clase_mediana']:
            out.append(dict(muestra=tag,coste=label,n=len(b),**b[label].value_counts().to_dict()))
    pd.DataFrame(out).fillna(0).to_csv(R/'sensibilidad.csv',index=False)
    print(pd.crosstab(z.clase,z.persist_175.fillna(-1)))
    print(z.groupby('clase')[['mae_30','mejor_30','min_mejor_30','racha_30','positivos_30','mae_intravela_30']].median().round(2))
    print('cajas',z.caja.sum(),(z.caja*z.ruptura).sum(),z.post_zona_min.count(),z.post_retest_min.count())
    print('motivos',a.motivo.value_counts().to_dict())
    print('ia',a.ia_voto.value_counts().to_dict(),a.ia_en_t0.sum())
    print('casos')
    print(a[a.alert_id.isin([272,274,275,289])][['alert_id','clase','clase_c0','clase_c2','clase_mediana','persist_min_30','persist_min_175','mae_30','mejor_30','mejor_175','min_mejor_175','positivos_30','racha_30','m1_contiguos']].to_string(index=False))
    print('invariantes',len(a),len(z),sum(z.persist_10.notna()),sum(z.persist_30.notna()),sum(z.persist_175.notna()))
if __name__=='__main__':run()
