"""Contraste retrospectivo de LAB-003. Solo lee mercado.csv. Véase DISENO.md."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PRIVATE = HERE.parents[2] / 'datos-privados' / 'LAB-003'
START, SPLIT, SKIP, BACK, END = [
    pd.Timestamp('2026-' + s, tz='UTC')
    for s in ['11-12', '12-01', '12-10', '12-12', '12-14 06:02']
]
EXTRA = 'stretch edad_extremo consumido pendiente5 mom5 eficiencia15 mecha cruces30 dist50 ruptura caja'.split()
BASE = 'coste_atr espacio_atr seno_hora coseno_hora'.split()
RAW = ['atr_pips','room'] + EXTRA
CLASSES = {'Oportuna', 'Prematura', 'Tardía', 'Baja calidad', 'Indeterminada'}
SEED = 31027


def prepare(df):
    d = df[['alert_id','symbol','direction','t0','clase'] + RAW].copy()
    d['t0'] = pd.to_datetime(d.t0, utc=True, format='mixed')
    d['alert_id'] = pd.to_numeric(d.alert_id)
    if d[['t0','symbol','direction','alert_id','clase']].isna().any().any() or d.alert_id.duplicated().any():
        raise ValueError('Clave ausente o ID repetido')
    if not set(d.clase) <= CLASSES:
        raise ValueError('Categorías desconocidas')
    for name in RAW:
        d[name] = pd.to_numeric(d[name], errors='raise')
    d = d.replace([np.inf, -np.inf], np.nan)
    d = d.sort_values(['t0','alert_id']).drop_duplicates(['symbol','direction','t0'])
    d['dia'] = d.t0.dt.normalize()
    angle = (d.t0.dt.hour * 60 + d.t0.dt.minute) * (2*np.pi/1440)
    d['seno_hora'], d['coseno_hora'] = np.sin(angle), np.cos(angle)
    d['coste_atr'] = 1 / d.atr_pips.where(d.atr_pips > 0)
    d['espacio_atr'] = d.room * d.coste_atr
    return d


def subset(d, gap):
    """Purgar por horizonte, descartar solapes antes de mirar etiquetas."""
    until = d.t0 + pd.Timedelta(minutes=max(30,gap))
    train = (d.t0>=START) & (until<SPLIT)
    test = (d.t0>=SPLIT) & (until<SKIP) | (d.t0>=BACK) & (until<=END)
    s = d[train | test].copy()
    s['periodo'] = np.where(s.t0 < SPLIT, 'nov', 'dic')
    if gap:
        free, keep = {}, []
        for i, row in s.iterrows():
            if row.symbol not in free or row.t0 > free[row.symbol]:
                keep.append(i)
                free[row.symbol] = row.t0 + pd.Timedelta(minutes=gap)
        s = s.loc[keep]
    return s


def xy(d):
    return d[BASE + EXTRA].to_numpy(dtype=float), d.clase.eq('Oportuna').to_numpy(dtype=float)


def predict(x, y, val):
    # Maximización cóncava penalizada. Intercepto sin penalización.
    mu, sd = x.mean(0), x.std(0)
    nonzero = sd > 1e-12
    def design(a):
        normalized = (a[:,nonzero] - mu[nonzero]) / sd[nonzero]
        return np.column_stack([np.ones(len(a)), normalized])
    z, v = design(x), design(val)
    penalty = np.diag([0.] + [10.] * (z.shape[1] - 1))
    coef = np.zeros(z.shape[1])
    def logistic(a):
        return 1/(1+np.exp(-np.clip(a,-500,500)))
    for _ in range(100):
        prob = logistic(z @ coef)
        w = prob * (1-prob)
        delta = np.linalg.solve(z.T @ (w[:,None]*z) + penalty, z.T @ (y-prob) - penalty @ coef)
        coef += delta
        if max(abs(delta)) < 1e-10:
            return logistic(v @ coef)
    raise ArithmeticError('Ajuste no convergente')


def dominance(a,b):
    """Delta de Cliff, positivo si el primer grupo tiende a ser mayor."""
    if not len(a) or not len(b):
        return np.nan
    return np.sign(np.subtract.outer(np.asarray(a,float), np.asarray(b,float))).mean()


def blocks(block_ids, delta):
    g = pd.Series(np.asarray(delta)).groupby(np.asarray(block_ids)).agg(['sum','size']).to_numpy()
    n = len(g)
    r = {'n': n, 'p025': np.nan, 'p975': np.nan, 'min_sin_uno': np.nan, 'max_sin_uno': np.nan}
    if n > 1:
        idx = np.random.default_rng(SEED).integers(0,n,(5000,n))
        draws = g[idx].sum(axis=1)
        omitted = g.sum(axis=0) - g
        r['p025'],r['p975'] = np.quantile(draws[:,0]/draws[:,1], [.025,.975])
        r['min_sin_uno'],r['max_sin_uno'] = np.quantile(omitted[:,0]/omitted[:,1], [0,1])
    return r


def describe(s):
    rows = []
    for label, period in s.groupby('periodo'):
        for var in RAW + BASE[:2]:
            a,b = [period.loc[period.clase.eq(k),var].dropna() for k in ['Oportuna','Prematura']]
            rows.append(dict(periodo=label, rasgo=var, n_o=len(a), n_p=len(b),
                             mediana_o=a.median(), mediana_p=b.median(), delta_cliff=dominance(a,b)))
    return pd.DataFrame(rows)


def score(d,gap):
    s = subset(d,gap)
    known = s[s.clase != 'Indeterminada'].dropna(subset=BASE+EXTRA)
    train, test = [known[known.periodo.eq(k)] for k in ['nov','dic']]
    r = {'separacion_min':gap}
    for period,cases in [('nov',train), ('dic',test)]:
        universe = s[s.periodo.eq(period)]
        n = len(universe)
        u = int(universe.clase.eq('Indeterminada').sum())
        o = int(universe.clase.eq('Oportuna').sum())
        counts = {'universo':n,'indeterminadas':u,'falta_rasgo':n-u-len(cases),
                  'o_min':o/n if n else np.nan,'o_max':(o+u)/n if n else np.nan,
                  'n':len(cases),'o':int(cases.clase.eq('Oportuna').sum())}
        r.update({period+'_'+k:v for k,v in counts.items()})
    x,y = xy(train)
    v,t = xy(test)
    if min(y.sum(),len(y)-y.sum()) < 10 or not len(t):
        return r,pd.DataFrame()
    preds = test[['alert_id','t0','clase']].copy()
    preds['separacion_min'] = gap
    diff = {}
    for name,prob in [('constante',np.full(len(t),y.mean())),
                      ('base',predict(x[:,:len(BASE)],y,v[:,:len(BASE)])),
                      ('ampliado',predict(x,y,v))]:
        preds[name] = prob
        diff[name] = (prob-t)**2
        r[name+'_brier'] = diff[name].mean()
        r[name+'_auc'] = (1+dominance(prob[t==1],prob[t==0]))/2
        r[name+'_media'] = prob.mean()
    loss = diff['ampliado'] - diff['base']
    r['delta_brier'] = loss.mean()
    for days in [1,2]:
        ids = (test.dia-SPLIT).dt.days // days
        r.update({f'b{days}_'+key:value for key,value in blocks(ids,loss).items()})
    return r,preds


def main():
    src = PRIVATE / 'mercado.csv'
    raw = pd.read_csv(src)
    if set(raw.alert_id)!=set(range(35,290)) or len(raw)!=255:
        raise ValueError('El corte debe incluir exactamente los IDs 35 a 289')
    d = prepare(raw)
    stats,pred = zip(*(score(d,g) for g in [0,30,175]))
    table = pd.DataFrame(stats)
    folder = PRIVATE/'validacion'
    folder.mkdir(exist_ok=True,mode=0o700)
    pd.concat(pred,ignore_index=True).to_csv(folder/'predicciones.csv',index=False)
    table.to_csv(HERE/'metricas.csv',index=False,float_format='%.9g')
    describe(subset(d,0)).to_csv(HERE/'rasgos.csv',index=False,float_format='%.9g')
    print('Filas, episodios y episodios en ventanas',len(raw),len(d),len(subset(d,0)))
    print('SHA256 del CSV', hashlib.sha256(src.read_bytes()).hexdigest())
    print(table.T.to_string())

if __name__=='__main__':
    main()
