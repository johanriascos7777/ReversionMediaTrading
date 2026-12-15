"""Controles secundarios definidos después del plan. No son pruebas confirmatorias."""
from estudio import D,R,MIN,pd,np,pair,read_td
from contrastes import ci
def main():
 d=pd.read_csv(D/'episodios.csv',parse_dates=['t0'])
 z=d[~d.duplicada & d.base_ok30.notna()].copy().reset_index(drop=True)
 frames={s:read_td(s) for s in z.symbol.unique()}
 OK=[]
 for a in z.itertuples():
  pip=.01 if 'JPY' in a.symbol else .0001
  x=frames[a.symbol].loc[a.t0+MIN:a.t0+30*MIN].close.values
  assert len(x)==30
  x=np.r_[0,(x-a.price)*(1 if a.direction=='BUY' else -1)/pip]
  OK.append([int(pair(x[k+1:k+11]-x[k]-1) is not None) for k in range(11)])
 ok=np.array(OK)
 assert np.array_equal(ok[:,0],z.base_ok10) and np.array_equal(ok[:,2],z.fija_ok10)
 out=[]
 for tag,col in [('ema','post_ema_min'),('zona','post_zona_min'),('nueva','post_zona_min')]:
  if tag+'_ok10' not in z:continue
  g=z[z[tag+'_ok10'].notna()]
  actual=g[tag+'_ok10'].to_numpy()
  assert np.array_equal(actual,ok[g.index,g[col].astype(int)])
  # Distribuir entre los episodios aceptados las esperas observadas del mismo símbolo.
  # Promedio exacto sobre las permutaciones. Mantiene la selección ex post.
  expected=pd.Series(index=g.index,dtype=float)
  for s,b in g.groupby('symbol'):
   expected.loc[b.index]=ok[b.index][:,b[col].astype(int)].mean(axis=1)
  out.append(dict(regla=tag,n=len(g),espera_mediana=g[col].median(),aceptados_t0=g.base_ok10.sum(),real=actual.sum(),
    misma_distribucion=expected.sum(),diferencia=(actual-expected).mean(),con_un_solo_retraso=int((g.groupby('symbol')[col].transform('nunique')==1).sum())))
 o=pd.DataFrame(out);print(o.round(3).to_string(index=False))
 o.to_csv(R/'tiempos.csv',index=False,float_format='%.7g')
 q=d[~d.duplicada]
 print('Medianas e incidencias por símbolo, solo automáticas cerradas')
 a=q[(q.ej_estado=='closed')&(q.ej_origen=='auto')]
 print(a.groupby('symbol').agg(n=('symbol','size'),demora=('ej_demora_orden_s','median'),p90=('ej_demora_orden_s',lambda v:v.quantile(.9)),spread=('ej_spread_pips','median'),mejora=('ej_mejora_entrada_pips','median')).round(3))
 for col in ['sesion','symbol']:
  print(pd.crosstab(z[col],z.clase))
 print('diferencias de clase',[(c,int((q[c]!=q.clase).sum())) for c in ('clase_c0','clase_c2','clase_mediana')])
 print('recuperaciones',pd.crosstab(q.clase,q.persist_175.fillna(-1)))
if __name__=='__main__':main()
