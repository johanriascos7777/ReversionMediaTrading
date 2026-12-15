"""Invariantes con datos sintéticos en memoria, sin leer archivos de mercado."""
import numpy as np
import pandas as pd
from validar import START, SPLIT, SKIP, BACK, RAW, blocks, dominance, prepare, score, subset

rng = np.random.default_rng(730)
n=256
x = pd.DataFrame(rng.normal(size=(n,len(RAW))),columns=RAW)
x['symbol'] = np.where(x.stretch>0,'EUR/USD','GBP/JPY')
x['direction']='BUY'
x['t0'] = [START+pd.Timedelta(hours=3*i) for i in range(n)]
x['alert_id'] = np.arange(n)
x['clase'] = np.where(x.mom5>0,'Oportuna','Prematura')
x['room'] = x.room.abs()+4
x['atr_pips'] = x.atr_pips.abs()+1
x['ruptura'] = 0
x['caja'] = 1
x['resultado_oculto'] = x.clase.eq('Oportuna')
r,pred = score(prepare(x),0)
assert r['delta_brier']<0
assert r['ampliado_auc']>.8
assert not pred.t0.between(SKIP,BACK,inclusive='left').any()
z = x.copy()
z.loc[z.t0>=SPLIT,'clase'] = 'Prematura'
z['resultado_oculto'] = False
r2,p2 = score(prepare(z),0)
assert pred.ampliado.equals(p2.ampliado) and pred.base.equals(p2.base)
assert np.isnan(r2['base_auc'])
# Un único extremo futuro no debe influir en la normalización de las demás filas.
z.loc[z.t0.eq(SPLIT), 'mom5'] = 1e8
_,p3 = score(prepare(z),0)
other = pred.t0>SPLIT
assert pred.ampliado[other].equals(p3.ampliado[other])
z = x.iloc[:6].copy()
z['t0']=[START, START+pd.Timedelta(minutes=30), START+pd.Timedelta(minutes=31),
         SPLIT-pd.Timedelta(minutes=30), SKIP-pd.Timedelta(minutes=23), BACK]
z['symbol']='GBP/JPY'
z.loc[0,'clase']='Indeterminada'
dup = z.iloc[[0]].assign(alert_id=10,clase='Oportuna')
s = prepare(pd.concat([dup,z],ignore_index=True))
assert set(subset(s,0).alert_id)=={0,1,2,5}
assert set(subset(s,30).alert_id)=={0,2,5}
assert set(subset(s,175).alert_id)=={0,5}
summary,_=score(s,30)
assert summary['nov_indeterminadas']==1 and summary['nov_n']==1
assert blocks([1,1,2],[0.5,0,0.25])['p025']==.25
assert dominance([0,1],[1,1])==-.5
print('Pruebas sintéticas correctas')
