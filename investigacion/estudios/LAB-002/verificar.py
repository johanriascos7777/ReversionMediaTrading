"""Comprobaciones de los agregados de LAB-002 después de generar los CSV."""
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
t = pd.read_csv(BASE/'contrastes.csv')
c = pd.read_csv(BASE/'control.csv')
f = pd.read_csv(BASE/'fidelidad.csv')
g = pd.read_csv(BASE/'cobertura.csv')
assert (f.ts == f.comunes + f.solo_ts).all()
assert (f.python == f.comunes + f.solo_py).all()
assert (f.iguales_pips <= f.comunes).all()
assert (g.total == g.completas + g.fin_de_semana + g.faltantes + g.fin_csv).all()
for table in [t,c]:
    assert (table.n + table.faltan == table.total).all()
    assert (table.A == table.ambos + table.solo_A).all()
    assert (table.B == table.ambos + table.solo_B).all()
    assert (table.n == table.ambos+table.solo_A+table.solo_B+table.ninguno).all()
    assert np.allclose(table.A_pct,table.A * 100 / table.n,rtol=0,atol=0.00001)
    assert np.allclose(table.B_pct,table.B * 100 / table.n,rtol=0,atol=0.00001)
    assert np.allclose(table.delta_pp,(table.B-table.A)*100/table.n,rtol=0,atol=0.00001)
for _,d in c.groupby(['symbol','year','contexto']):
    parts = d.set_index('prueba')
    assert parts.loc['recorte','solo_B'] == 0
    assert parts.loc['recorte','B'] == parts.loc['precio','A']
    assert abs(parts.loc['mismo_fin','delta_pp'] - parts.loc['precio','delta_pp']
               - parts.loc['recorte','delta_pp']) < .00002
cols = ['n','total','faltan','ambos','solo_A','solo_B','ninguno','A','B']
for _, d in t[t.serie=='principal'].groupby(['coste','fin_B']):
    all_rows = d[(d.year=='todos')&(d.symbol=='todos')][cols].iloc[0]
    for year, symbol in [(False,True),(True,False),(False,False)]:
        assert all_rows.equals(d[(d.year=='todos').eq(year)&(d.symbol=='todos').eq(symbol)][cols].sum())
print('Cuadran cobertura, incidencias, contraste emparejado, descomposición, años y pares.')

# Si existe la transferencia, recalcular los conteos de LAB-002 con lectura
# directa de cierres, en puntos decimales, sin usar outcomes ni la EMA.
transfer = BASE.parents[1]/'datos-privados/LAB-003/x4.csv'
if transfer.exists():
    from replica import source
    from decimal import Decimal
    from datetime import timedelta
    orders = pd.read_csv(transfer,parse_dates=['t0'])
    for (symbol,year), rows in orders.groupby(['symbol','year']):
        raw = pd.read_csv(source(symbol,year,False),usecols=['datetime','close'],
                          parse_dates=['datetime'], dtype={'close':str})
        ny = raw.datetime.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
        wd = ny.dt.weekday
        closed = ((wd == 4)&(ny.dt.hour>=17)) | (wd == 5) | ((wd == 6)&(ny.dt.hour<17))
        close = dict(zip(raw.datetime[~closed] + timedelta(minutes=1),raw.close[~closed]))
        n = hit_a = hit_b = hit_b12 = 0
        cost = Decimal({'EUR/USD':'0.8','EUR/GBP':'1.2','GBP/USD':'1.3'}[symbol])
        for row in rows.itertuples():
            assert float(close[row.t0]) == row.price
            if not all(row.t0 + timedelta(minutes=i) in close for i in range(1,13)):
                continue
            series = [Decimal(close[row.t0 + timedelta(minutes=i)]) for i in range(13)]
            scale = 10000 if row.direction=='BUY' else -10000
            def two(start,end):
                signs = [(v - series[start])*scale > cost for v in series[start+1:end+1]]
                return any(x and y for x,y in zip(signs,signs[1:]))
            n += 1
            hit_a += two(0,10)
            hit_b += two(2,10)
            hit_b12 += two(2,12)
        subset = t[(t.serie=='principal')&(t.year==str(year))&(t.symbol==symbol)&(t.coste=='C3-04')]
        assert subset.A.eq(hit_a).all() and subset.n.eq(n).all() and len(rows)==subset.total.iloc[0]
        assert subset[subset.fin_B==10].B.item()==hit_b and subset[subset.fin_B==12].B.item()==hit_b12
        print(symbol,year,n,hit_a,hit_b,hit_b12)
