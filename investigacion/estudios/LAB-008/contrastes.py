"""Contrastes definidos en el plan. Todos los resultados se calculan sin conexión."""
from precios import *

def report(g,group,name,out):
    for key,x in g.groupby(group):
        f=x.good.mean()
        against=x.good_opp.mean()
        row=dict(muestra=name,grupo='+'.join(group),valor='+'.join(str(int(a)) for a in key),
                 n=len(x),resiste=int(x.good.sum()),opuesto=int(x.good_opp.sum()),
                 saldo_pp=(f-against)*100,sin_spread=int(x.good_mid.sum()),sin_spread_opuesto=int(x.good_mid_opp.sum()),
                 par30=int(x.pair30.sum()),opuesto30=int(x.pair30_opp.sum()),adverso=int(x.adverse30.sum()),
                 rompe30=int(x.break30.sum()),p90_atr=x.mae30.quantile(.90),
                 n175=x.pair175.count(),par175=int(x.pair175.sum()),opuesto175=int(x.pair175_opp.sum()))
        out.append(row)

def bootstrap(x, flag, target, days=1):
    c=x.dropna(subset=[target]).copy()
    # Días enteros UTC a partir de la primera fecha de la muestra.
    block=(c.t.dt.normalize()-c.t.min().normalize()).dt.days//days
    z=c.groupby([block,flag])[target].agg(['sum','count']).unstack(fill_value=0)
    rng=np.random.default_rng(8008)
    w=rng.multinomial(len(z),np.full(len(z),1/len(z)),10000)
    den=w@z['count'].values
    num=w@z['sum'].values
    valid=np.all(den>0,axis=1)
    q=np.diff(num[valid]/den[valid],axis=1).ravel()
    return dict(grupo=flag,medida=target,n=len(c),dias=days,bloques=len(z),replicas=int(valid.sum()),
          diferencia_pp=c.groupby(flag)[target].mean().diff().iloc[-1]*100,
          li=np.quantile(q,.025)*100,ls=np.quantile(q,.975)*100)

def prob(x,y,z):
    # Regresión logística por Newton, regularización L2 unitaria, intercepto sin penalizar.
    mu,sd=x.mean(axis=0),x.std(axis=0)
    sd[sd<1e-8]=1
    u=np.c_[np.ones(len(x)),(x-mu)/sd]
    v=np.c_[np.ones(len(z)),(z-mu)/sd]
    penalty=np.eye(u.shape[1])
    penalty[0,0]=0
    b=np.zeros(u.shape[1])
    expit=lambda a:1/(1+np.exp(-np.clip(a,-50,50)))
    for _ in range(80):
        p=expit(u@b)
        update=np.linalg.solve((u.T*(p*(1-p)))@u+penalty,u.T@(p-y)+penalty@b)
        b-=update
        if abs(update).max()<1e-9: break
    else: raise ArithmeticError('Sin convergencia')
    return expit(v@b)

def temporal(d,name,split=None,extra_flag="shape"):
    c=d.copy()
    hr=(c.t.dt.hour+c.t.dt.minute/60)*2*np.pi/24
    c['sin']=np.sin(hr)
    c['cos']=np.cos(hr)
    c['gap5']=c.room/c.atr
    c['logatr']=np.log(c.atr)
    c['buy']=c.side.eq('BUY').astype(float)
    c=pd.get_dummies(c,columns=['symbol'],dtype=float)
    cols=['sin','cos','logatr','gap5','stretch','buy']+[k for k in c if k.startswith('symbol_')]
    boundary=T(split or '2026-12-01')
    train=c[c.t+30*M<boundary]
    test=c[c.t>=boundary].copy()
    assert len(train)>0 and train.t.max()+30*M<test.t.min()
    y=test.good.values
    run={}
    for tag,extra in [('contexto',[]),('contexto_coste',['cost']),('contexto_coste_'+('forma' if extra_flag=='shape' else 'cruce'),['cost',extra_flag])]:
        features=cols+extra
        p=prob(train[features].to_numpy(),train.good.values,test[features].to_numpy())
        run[tag]=(y-p)**2
    out=[]
    prev=None
    for tag,z in run.items():
        for days in [1,2]:
            block=(test.t.dt.normalize()-test.t.min().normalize()).dt.days//days
            row=dict(muestra=name,modelo=tag,n_nov=len(train),n_dic=len(test),brier=z.mean(),dias=days,bloques=block.nunique())
            if prev is not None:
                q=pd.DataFrame(dict(b=block.values,d=z-prev)).groupby('b').d.agg(['sum','count']).values
                w=np.random.default_rng(8008).multinomial(len(q),np.full(len(q),1/len(q)),10000)
                a,b=(w@q).T
                row.update(cambio=(z-prev).mean(),li=np.quantile(a/b,.025),ls=np.quantile(a/b,.975))
            out.append(row)
        prev=z
    return out

def main():
    a=pd.read_csv(R/'alertas.csv',parse_dates=['t'])
    d=a.dropna(subset=['good','shape']).copy()
    d['balance']=d.good-d.good_opp
    assert not ((d.month==11)&((d.t+175*M).dt.month==12)).any()
    print('cobertura',len(a),a.spr.notna().sum(),a.good.notna().sum(),len(d),
          d.pair175.count(),'ejecutadas',d.opened.sum(), 'al menos una cotización faltante a 30',a.good.isna().sum())
    out,prec,forecast=[],[],[]
    groups=[('todas',d),('noviembre',d[d.month==11]),('diciembre',d[d.month==12]),
            ('sin_marcadas',d[d.sel==0]),('sin_EURGBP',d[d.symbol!='EUR/GBP']),
            ('td_02',d[d.err<=.2+EPS]),('capital_1',d[d.price_err.abs()<=1+EPS]),
            ('abiertas',d[d.opened==1]),('sin_apertura',d[d.opened==0]),
            ('otras_horas',d[d.t.dt.hour!=22]),('hora22',d[d.t.dt.hour==22])]
    for label,z in groups:
        for flags in [['shape'],['high'],['shape','high'],['consumed']]:
            report(z,flags,label,out)
        if label in ('todas','sin_marcadas','sin_EURGBP','capital_1','abiertas','td_02'):
            forecast.extend(temporal(z,label))
    for flag in ['shape','high']:
        for target in ['good','balance','adverse30','good_mid','pair30','pair175']:
            for days in [1,2]:
                prec.append(bootstrap(d,flag,target,days))
    write(out,'grupos.csv')
    write(prec,'intervalos.csv')
    write(forecast,'pronostico.csv')
    positions=pd.read_csv(R/'posiciones.csv',parse_dates=['t'])
    views=[]
    for label,frame in [('todas',positions),('noviembre',positions[positions.t.dt.month==11]),
                        ('diciembre',positions[positions.t.dt.month==12]),('sin_marcadas',positions[~positions.sel])]:
        for flag in ['shape','high','caro','consumed']:
            for v,g in frame.groupby(flag):
                pos=g[g.positive]
                views.append(dict(muestra=label,grupo=flag,valor=int(v),n=len(g),
                    verdes=len(pos),sin_verde=int((~g.positive).sum()),n30=g.late30.count(),
                    demora30=int(g.late30.sum()),n175=g.late_contract.count(),demora175=int(g.late_contract.sum()),
                    verde60=int(g.run60.sum()),espera_verdes_s=pos['first'].median(),
                    duracion_verdes_s=pos.green.median(),mejor_instante_verdes_s=pos.best_s.median(),
                    peor_previo_verdes_usd=pos.prior.median(),
                    recupera_pip1=int((~g.positive & g.pip1positive).sum()),
                    pierde_pip1=int((g.positive & ~g.pip1positive).sum())))
    write(views,'fases.csv')

if __name__=='__main__':
    main()
