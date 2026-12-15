"""Exploración posterior a la comparación de familias. Sin reoptimización."""
from actividad import *
def main():
 d=pd.read_csv(D/'actividad.csv',parse_dates=['t0'],dtype={'periodo':str})
 cuts=d[d.periodo=='2025'].groupby('symbol').autocorr.median()
 d['alta']=d.autocorr>d.symbol.map(cuts)
 out=[]
 for period,g in d.groupby('periodo'):
  for group,b in [('todos',g),*list(g.groupby('symbol')),*list(g.groupby(g.t0.dt.quarter))]:
   if not len(b) or b.alta.nunique()<2:continue
   h=b.alta.to_numpy(float)
   y=b.pipsaldo.to_numpy()
   delta,lo,hi,p,B=estimates(b,[y*h,y*(1-h)],[h,1-h])
   out.append(dict(periodo=period,grupo=group,n=len(b),n_alta=int(h.sum()),semanas=B,delta=delta,li=lo,ls=hi))
 result=pd.DataFrame(out)
 print(result.round(3).to_string(index=False))
 result.to_csv(R/'replica_autocorrelacion.csv',index=False,float_format='%.6g')
 print('cortes',cuts.to_dict())
if __name__=='__main__':main()
