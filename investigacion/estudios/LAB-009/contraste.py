"""Exploración. Intervalos por bloque preservando pares y ponderación por alerta."""
from medir import J, V, EPS, H, M
from contrastes import prob
import numpy as np
import pandas as pd
from functools import lru_cache

def data():
    r = pd.read_csv(V/'medidas.csv',parse_dates=['t'])
    r['usable'] = (r.n>=H)&(r.err<=1+EPS)
    r['pending'] = r.usable & (r.hit.fillna(H+1)>15)
    r['hourly'] = np.where(r.scale.notna(),(r.gap<=r.scale+EPS).astype(float),np.nan)
    r['both'] = r.hourly*r.near
    r['logscale'] = np.log(r.gap/r.scale)
    r['logatr'],r['loggap'] = np.log(r.atr),np.log(r.gap)
    theta = (r.t.dt.hour+r.t.dt.minute/60)*2*np.pi/24
    r['sin'],r['cos'] = np.sin(theta),np.cos(theta)
    r['buy'] = r.side.eq('BUY').astype(float)
    r['balance'] = r.first_win-r.first_loss
    return r

def save(name,records):
    pd.DataFrame(records).to_csv(J/(name+'.csv'),index=False,float_format='%.8g')

@lru_cache(maxsize=16)
def weights(n):
    return np.random.default_rng(9009).multinomial(n,np.full(n,1/n),size=10000).astype(float)

def ci(b,measures,days,flag=None):
    # Sin flag, media de la diferencia emparejada. Con flag, grupo 1 menos 0.
    ix = (b.t.dt.normalize()-pd.Timestamp('2024-12-30')).dt.days//days
    k,codes = pd.factorize(ix,sort=True)
    w = weights(len(codes))
    results = []
    for v in ([0,1] if flag else [None]):
        z = np.ones(len(b),bool) if v is None else (b[flag].values==v)
        num = np.zeros((len(codes),len(measures)))
        np.add.at(num,k[z],b.loc[z,measures].to_numpy(float))
        den = np.bincount(k[z],minlength=len(codes))
        denom = w@den
        results.append((w@num)/np.where(denom>0,denom,np.nan)[:,None])
    samples = results[-1] if not flag else results[1]-results[0]
    bounds = np.nanquantile(samples,[.025,.975],axis=0)
    return len(codes),np.isfinite(samples[:,0]).sum(),bounds

def summary(x,cohort,cut,flag='all',value=''):
    n = len(x)
    return dict(serie=cohort,muestra=cut,grupo=flag,valor=value,n=n,movil=int(x.arrived.sum()),
        pct=100*x.arrived.mean(),a30=int(x.fast.sum()),cierre=x.finish.count(),dos=int(x.confirmed.sum()),
        fijo=int(x.original.sum()),cierre_fijo=x.fixed_close.count(),solo_movil=int((x.arrived-x.original).sum()),
        media_mitad=int((x.fraction<.5).sum()),nivel_en_contra=int((x.fraction<=0).sum()),
        m15=x.other.count(),sin_extremo=int(x.clean.sum()),opuesto=int(x.opposed.sum()),
        primero=int(x.first_win.sum()),primero_opuesto=int(x.first_loss.sum()),
        saldo_pp=100*x.balance.mean(),toque_mediana=x.hit.median(),adverso_p90=x.mae_atr.quantile(.9),
        con_vela_p90=(x.mae_inc/x.atr).quantile(.9),adverso_175_p90=(x.adverse175/x.atr).quantile(.9))

def counts(d):
    desc,interval,coverage = [],[],[]
    for cohort,raw in d.groupby('cohort'):
        x = raw[raw.usable]
        duration = 1 if cohort=='tabla' else 7
        for key,part in raw.groupby('near'):
            missing = int((~part.usable).sum())
            yes = part.loc[part.usable,'arrived'].sum()
            coverage.append(dict(serie=cohort,cerca=key,total=len(part),incompletas=int((part.n<H).sum()),
                sin_ancla=int(((part.n>=H)&~part.usable).sum()),sin_clasificar=missing,si=int(yes),
                minimo=100*yes/len(part),maximo=100*(yes+missing)/len(part)))
        groups = {'base':x,'sin_EURGBP':x[x.symbol!='EUR/GBP'],'previas180':x[x.prior180==1]}
        if cohort=='tabla':
            groups.update(sin_fichas=x[~x.selected],estricta=x[x.err<=.2+EPS],aperturas=x[x.opened])
            # Robustez por episodio, mismo extremo durante las tres horas siguientes.
            omit = set()
            for _,g in x.groupby(['symbol','side']):
                last = {}
                for i,a in g.sort_values('t').iterrows():
                    level = round(a.price + (1 if a.side=='SELL' else -1)*a.barrier*(.01 if 'JPY' in a.symbol else .0001),7)
                    if level in last and a.t-last[level]<=180*M: omit.add(i)
                    else: last[level]=a.t
            groups['sin_repeticion'] = x.drop(index=list(omit))
        for label,b in groups.items():
            desc.append(summary(b,cohort,label))
            for f in ['near','macd','hourly','both','ahead15','near15','half15']:
                a = b[b.pending] if f.endswith('15') else b
                a = a[a[f].notna()]
                for val,g in a.groupby(f):
                    desc.append(summary(g,cohort,label,f,int(val)))
                if label!='base' and not (label=='sin_fichas' and f=='both'): continue
                cols = ['arrived','confirmed','original','opposed','balance','clean']
                delta = a.groupby(f)[cols].mean().diff().iloc[-1]
                for days in (duration,2*duration):
                    n,m,bounds = ci(a,cols,days,f)
                    for j,key in enumerate(cols):
                        interval.append(dict(serie=cohort,muestra=label,grupo=f,medida=key,
                           n=len(a),dias=days,bloques=n,replicas=m,pp=100*delta[key],
                           li=100*bounds[0,j],ls=100*bounds[1,j]))
        for name,g in x.groupby('symbol'):
            desc.append(summary(g,cohort,name))
            for f in ['near','both']:
                for val,h in g.groupby(f):
                    desc.append(summary(h,cohort,name,f,int(val)))
    save('resumen',desc)
    save('intervalos',interval)
    save('cobertura',coverage)

def brier(d):
    # Sin dummy de par para no ajustar ficticiamente un nivel de JPY con datos de otros pares.
    controls = ['logatr','sin','cos','stretch','buy']
    start = controls+['distance']
    now = start+['left15']
    trials = [('distancia',controls,['distance']),('cerca',start,['near']),('histograma',start,['macd']),
              ('horario',start,['logscale']),('horario_pips',start+['loggap'],['logscale']),
              ('conjunta',start,['both']),('avance15',now,['ahead15']),('mitad15',now,['half15']),
              ('restante15',start,['left15'])]
    records=[]
    for label,basic,more in trials:
        part = d[d.pending] if label.endswith('15') else d[d.usable]
        part = part.dropna(subset=basic+more)
        train = part[part.cohort=='2025']
        for name,test in part[part.cohort!='2025'].groupby('cohort'):
            assert train.t.max()+H*M<test.t.min()
            test = test.copy()
            outcomes = ['arrived','original','opposed']
            mean = {}
            for target in outcomes:
                def score(cols):
                    yhat = prob(train[cols].to_numpy(float),train[target].to_numpy(float),test[cols].to_numpy(float))
                    return (test[target].values-yhat)**2
                baseline,augmented = score(basic),score(basic+more)
                mean[target] = (baseline.mean(),augmented.mean())
                test['d_'+target] = augmented-baseline
            days = 1 if name=='tabla' else 7
            for size in [days,2*days]:
                n,m,bounds = ci(test,['d_'+v for v in outcomes],size)
                for j,target in enumerate(outcomes):
                    old,new = mean[target]
                    records.append(dict(serie=name,contraste=label,medida=target,ajuste=len(train),
                        prueba=len(test),dias=size,bloques=n,replicas=m,base=old,ampliado=new,
                        cambio=new-old,li=bounds[0,j],ls=bounds[1,j]))
    save('brier',records)

def symmetry(d):
    records=[]
    for name,x in d[d.usable].groupby('cohort'):
        days = 1 if name=='tabla' else 7
        subsets = {'todas':x, 'dos_criterios':x[x.both==1], 'fuera':x[x.both==0],
                   'cerca':x[x.near==1], 'horario':x[x.hourly==1]}
        if name=='tabla':
            subsets.update(sin_siete=x[(x.both==1)&~x.selected],abiertas=x[(x.both==1)&x.opened])
        for tag,part in [*subsets.items(),('mitad15',x[(x.pending15==1)&(x.half15==1)]),
                         ('sin_mitad15',x[(x.pending15==1)&(x.half15==0)])]:
            for level in (['movil15'] if tag.endswith('15') else ['fijo','movil']):
                c = part.copy()
                a,b = dict(fijo=('static','opposite'),movil=('hit','mirror0'),movil15=('hit','mirror15'))[level]
                pos = c[a].fillna(H+1)
                neg = c[b].fillna(H+1)
                c['signed'] = np.sign(pos-neg)*-1
                for size in (days,days*2):
                    n,m,bounds = ci(c,['signed'],size)
                    records.append(dict(serie=name,muestra=tag,nivel=level,n=len(c),
                        favor=int((pos<neg).sum()),contra=int((pos>neg).sum()),
                        empate=int(((pos==neg)&(pos<=H)).sum()),ninguno=int(((pos==neg)&(pos>H)).sum()),
                        llegan_tras_contra=int(((pos>neg)&(pos<=H)).sum()),
                        dias=size,bloques=n,saldo_pp=100*c.signed.mean(),li=100*bounds[0,0],ls=100*bounds[1,0]))
    save('simetria',records)

if __name__=='__main__':
    d=data()
    counts(d)
    brier(d)
    symmetry(d)
