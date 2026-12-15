"""Comprobación secundaria del emparejamiento. Posterior al primer resultado."""
from universo import *
def main():
 d=pd.read_csv(D/'inicios.csv',parse_dates=['t0','control'])
 assert (d.sort_values('t0').groupby('symbol').t0.diff().dropna()>90*MIN).all()
 z=d.dropna(subset=['control'])
 assert ((z.t0-z.control).abs()>70*MIN).all()
 assert (z.t0.dt.hour==z.control.dt.hour).all()
 assert (z.t0.dt.to_period('W-SUN')==z.control.dt.to_period('W-SUN')).all()
 out=[]
 for lab,h in [('pareado',z),('atr_10',(z[(z.atr/z.atr_control-1).abs()<=.1])),('sin_EURGBP',z[z.symbol!='EUR/GBP'])]:
  for year,g in [('ambos',h),*list(h.groupby('year'))]:
   delta,lo,hi,p,B=estimates(g,[(g.primero-g.primero_control).values],[np.ones(len(g))])
   out.append(dict(muestra=lab,periodo=year,n=len(g),saldo=g.primero.mean(),control=g.primero_control.mean(),delta=delta,li=lo,ls=hi,semanas=B))
 o=pd.DataFrame(out);o.to_csv(R/'sensibilidad.csv',index=False,float_format='%.7g')
 print(o.round(4).to_string(index=False))
if __name__=='__main__':main()
