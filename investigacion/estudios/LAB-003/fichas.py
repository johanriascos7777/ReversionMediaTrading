"""Visor privado sin recursos externos. Solo transformaciones de la investigación."""
from estudio import D,MIN,read_td,pd,np
import json,math
from pathlib import Path
def main():
    import sys,estudio
    ext='--ext297' in sys.argv
    dest=D/'ext297' if ext else D
    if ext:estudio.CUT=pd.Timestamp('2026-12-14 12:43:00')
    data=pd.read_csv(dest/'episodios.csv').copy()
    fs={s:read_td(s,ext) for s in data.symbol.unique()}
    records=[]
    for a in data.itertuples():
        t=pd.Timestamp(a.t0);d=fs[a.symbol]
        p=.01 if 'JPY' in a.symbol else .0001
        y=(d.reindex(pd.date_range(t,t+int(a.m1_contiguos)*MIN,freq='min')).close-a.price)/p*(1 if a.direction=='BUY' else -1)-1
        assert y.iloc[1:].notna().all()
        records.append([0]+y.iloc[1:].round(3).tolist() if a.ancla_ok else [])
    data['traza']=records
    payload=data.to_json(orient='records',force_ascii=False,double_precision=6).replace('</','<\\/')
    page=Path(__file__).with_name('visor.html').read_text().replace('/*datos*/[]',payload)
    if ext:
        page=page.replace('Última · A289','A289').replace('</button></div><div id="num"','</button><button type="button" data-id="297">Última · A297</button></div><div id="num"')
        page=page.replace('Corte de mercado 14 dic 2026, 06:02 UTC. Corte de ejecución 06:04:36 UTC.','14 dic 2026 UTC. A35 a A288 al corte inicial de las 06:02, ejecución 06:04:36. A289 a A297 al corte de las 12:43, ejecución 12:45:20.').replace('Trayectorias de Cascada v3</h1>', 'Trayectorias de Cascada v3</h1><p><strong>Seguimiento adicional</strong> · Se completó A289 y se incorporaron A290 a A297. Los análisis iniciales mantienen su corte.</p>')
    (dest/'Auditorias-Cascada.html').write_text(page)
if __name__=='__main__':main()
