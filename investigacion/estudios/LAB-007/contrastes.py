"""Recuentos y sensibilidad. Ejecutar después de medir.py para 12 y 24 horas."""
from pathlib import Path
import numpy as np
import pandas as pd

D = Path('investigacion/datos-privados/LAB-007')
R = Path(__file__).resolve().parent
a = pd.read_csv(D/'medidas12.csv', parse_dates=['start','t','end'])
a['mes'] = a.t.dt.month
a['seleccion'] = a.verdict.isin(['peligrosa','no_aprobado'])
a['caro'] = a.cost >= .5
a['contra'] = a.drift <= -1
a['distante'] = a.distance10 <= -1
a['aviso'] = a.caro | a.contra
a['tramo60'] = a.run.ge(60).astype(int)
a['sin_fase'] = a['first'].isna().astype(int)
# El contrato termina a los 175 min de la señal. Distinto del seguimiento desde apertura.
a['plazo'] = np.where(a['first'] + a.delay <= 10500, 0,
                      np.where((a['last'] + a.delay >= 10500) & (a.gap == 0), 1, np.nan))
assert not ((a.mes==11)&((a.start+pd.Timedelta(minutes=175)).dt.month==12)).any()
b = a[a.late10.eq(1) & a.drift.notna() & a.distance10.notna()].copy()
assert a.late10.sum()==len(b)==75
out = []


def compare(data, grouping, sample, targets):
    for flag,g in data.groupby(grouping):
        for target in targets:
            y = g[target].dropna()
            out.append(dict(muestra=sample, corte=grouping, grupo=int(flag), resultado=target,
                            total=len(g), resueltos=len(y), casos=int(y.sum()), faltan=len(g)-len(y)))


def interval(d, flag, target, days=1):
    # El bloque UTC mantiene juntos los pares con la misma fecha de señal.
    c = d.dropna(subset=[target]).copy()
    block = (c.t.dt.normalize() - a.t.min().normalize()).dt.days//days
    k = c.groupby([block,flag])[target].agg(['sum','count']).unstack(fill_value=0)
    rng = np.random.default_rng(7007)
    weights = rng.multinomial(len(k),np.full(len(k),1/len(k)),size=10000)
    num,den = weights@k['sum'].values,weights@k['count'].values
    valid = np.all(den>0,axis=1)
    diff = np.diff(num[valid]/den[valid],axis=1).ravel()
    point = c.groupby(flag)[target].mean().diff().iloc[-1]
    print(flag,target,days,'días',len(k),'bloques',int(valid.sum()),'réplicas',
          np.round(100*np.r_[point,np.quantile(diff,[.025,.975])],2))


for d,flag in [(a,'caro'),(b,'contra'),(b,'aviso'),(b,'distante')]:
    for sample,frame in [('todas',d),('noviembre',d[d.mes==11]),('diciembre',d[d.mes==12]),
                         ('sin_seleccion',d[~d.seleccion]),('sin_EURGBP',d[d.symbol!='EUR/GBP']),
                         ('solo_auto',d[d.source=='auto']),('sin_huecos',d[d.gap==0])]:
        compare(frame,flag,sample,['late10','late30','late60','late175','plazo','p_late30','tramo60','sin_fase'])
    for days in (1,2):
        interval(d,flag,'late30',days)
    interval(d,flag,'plazo')
    interval(d[~d.seleccion],flag,'late30')
for pair,frame in a.groupby('symbol'):
    compare(frame,'caro',pair,['late30','plazo','tramo60'])
compare(a,'breakout','ancla_1',['late30'])
compare(a[a.err<=.20000001],'breakout','ancla_02',['late30'])
print('Parte del precio',a.part.count(),a.part.min())
print('Tres horizontes',a[['late10','late30','late175','plazo']].agg(['count','sum']))
for hours in [12,24]:
    df = pd.read_csv(D/f'medidas{hours}.csv')
    c = df[df.length>=175]
    for limit in [1,.2]:
        g = c[c.err<=limit+1e-8]
        h = g[~g.half.le(175)]
        print(hours,limit,'anclas, sin par a 175, retornos después, tras extremo, incompletas sin retorno',
              len(g),len(h),int(h.half.notna().sum()),int(h[h.half.notna()].prior_extreme.sum()),
              int((h.half.isna() & h.length.lt(60*hours)).sum()))
    print('Control simétrico (precio de señal y un spread)')
    for t in (175,60*hours):
        for sample in [c[c.length>=t],c[c.length>=60*hours]]:
            x,y = sample.same.le(t),sample.opposite.le(t)
            print(t,len(sample),x.sum(),y.sum(),(x&y).sum())
    for mark in (10,30):
        g = c[~c.half.le(mark)].copy()
        g['rompio'] = g.break_min.le(mark)
        g['sin_par175'] = (~g.half.le(175)).astype(int)
        g['mes'] = pd.to_datetime(g.t).dt.month
        if hours==12:
            for sample,frame in [('todas',g),('noviembre',g[g.mes==11]),('diciembre',g[g.mes==12])]:
                compare(frame,'rompio',sample+str(mark),['sin_par175'])
    focus = df[df.verdict.isin(['peligrosa','no_aprobado']) & df['first'].isna() &
               (df['last']+df.delay>=10500) & (df.gap==0)]
    assert len(focus)==8
    print(hours,'8 casos, retornos después de 180 min por supuesto',focus[['zero','half','full']].gt(180).sum())
    print('Primer retorno tras 175/180 y después del cierre, sin verde de Capital')
    z = df[df['first'].isna()]
    print(z.half.gt(175).sum(),z.half.gt(180).sum(),(z.half.gt(180)&z.after_close.eq(True)).sum())
pd.DataFrame(out).to_csv(R/'contrastes.csv',index=False)

# Reconciliación de las fases de Capital y los retornos de mercado observados.
recovery = []
for hours in [12,24]:
    df = pd.read_csv(D/f'medidas{hours}.csv')
    missed = df[df['first'].isna()].copy()
    complete = (missed['last']+missed.delay>=10500) & (missed.gap==0)
    manual = missed.verdict.isin(['peligrosa','no_aprobado'])
    assert len(missed)==32 and complete.sum()==17 and (complete & manual).sum()==8
    assert missed.length.notna().all() and missed[~complete].tp.sum()==5
    for name,mask in [('todas',complete|~complete),('plazo',complete),
                      ('marcadas_plazo',complete&manual),('otras_plazo',complete&~manual),
                      ('sin_cobertura',~complete)]:
        subset = missed[mask]
        for cost in ['zero','half','full']:
            m = subset[cost]
            after = m.gt(180)
            censored = m.isna() & subset.length.lt(60*hours)
            counts = dict(hasta175=int(m.le(175).sum()),de176a180=int(m.between(176,180).sum()),
                          despues180=int(after.sum()),sin_retorno_completa=int((m.isna()&~censored).sum()),
                          sin_retorno_parcial=int(censored.sum()))
            assert sum(counts.values()) == len(subset)
            recovery.append(dict(horas=hours,muestra=name,ajuste=cost,n=len(subset),**counts,
                                 despues180_y_cierre=int((after & subset.after_close.eq(True)).sum()) if cost=='half' else '',
                                 despues180_con_ruptura=int(subset[after].prior_extreme.sum()) if cost=='half' else ''))
pd.DataFrame(recovery).to_csv(R/'retornos.csv',index=False)
