"""Anexo posterior al corte. Nunca reabre ni reemplaza los datos del estudio original."""
import estudio
from estudio import D, R, pd, np, json, tf, read_td, evaluate, hashlib
from disponibilidad import enrich
E=D/'ext297'
def main():
    estudio.CUT=pd.Timestamp('2026-12-14 12:43:00')
    rows=json.loads((E/'alertas.json').read_text())
    ej=pd.read_csv(E/'ejecucion.csv')
    original=pd.read_csv(D/'episodios.csv',parse_dates=['t0'])
    prev=json.loads((D/'alertas.json').read_text())
    assert len(rows)==len(ej)==263 and len(prev)==255
    assert [a['alert_id'] for a in rows]==list(range(35,298))
    for a,b in zip(prev,rows):
        for c in ('alert_id','symbol','direction','t0','price','atr5','room','ema1','ema5','ema15','stretch'):
            assert a[c]==b[c]
    frames={sym:read_td(sym,True) for sym in original.symbol.unique()}
    obs=[]
    for sym,df in frames.items():
        df['e1']=df.close.ewm(span=100,adjust=False).mean()
        df['e50']=df.close.ewm(span=50,adjust=False).mean()
        g,h=tf(df,5),tf(df,15)
        spread=original.loc[original.symbol==sym,'coste_mediana_par'].iat[0]
        for a in rows:
            if a['alert_id']>=289 and a['symbol']==sym:
                obs.append(evaluate(a,df,g,h,spread))
    extra=pd.DataFrame(obs).merge(ej,on='alert_id',validate='one_to_one').sort_values('alert_id').reset_index(drop=True)
    extra['t0']=pd.to_datetime(extra.t0)
    for k in ['price','ema1','ema5','ema15','atr5','stretch','room','room15','extreme']:extra[k]=pd.to_numeric(extra[k])
    assert len(extra)==9 and extra.alert_id.is_unique
    extra=enrich(extra,frames)
    result=pd.concat([original[original.alert_id<289],extra],ignore_index=True).copy()
    result['duplicada']=result.duplicated(['t0','symbol','direction'])
    result['corte_mercado_utc']=np.where(result.alert_id<289,'2026-12-14 06:02:00','2026-12-14 12:43:00')
    result['corte_ejecucion_utc']=np.where(result.alert_id<289,'2026-12-14 06:04:36','2026-12-14 12:45:20')
    assert len(result)==result.alert_id.nunique()==263
    print(extra[['alert_id','symbol','direction','t0','delta_t0_pips','m1_contiguos','clase','ej_estado','ej_pos_id','persist_min_30','mejor_30','mae_30','disp_min','disp_ok']].to_string(index=False))
    print(pd.crosstab(result.cobertura,result.clase,margins=True))
    print(pd.crosstab(result.ej_estado,result.clase,margins=True))
    result.to_csv(E/'episodios.csv',index=False,float_format='%.12g')
    (E/'fuentes.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in [D/'episodios.csv',E/'alertas.json',E/'ejecucion.csv',*sorted((E/'td').glob('*.json'))]))
if __name__=='__main__':main()
