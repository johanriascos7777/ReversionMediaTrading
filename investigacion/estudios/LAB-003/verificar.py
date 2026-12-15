"""Comprobación local del corte, clasificación, censura y seguimiento, sin servicios."""
from estudio import D,R,pd,np,read_td,MIN,hashlib,Path
import estudio
def verify():
    for file in [D/'fuentes.sha256',D/'ext297/fuentes.sha256',D/'capital.sha256']:
        for line in file.read_text().splitlines():
            if not line:continue
            digest,key=line.split('  ',1)
            # Las huellas del corte original conservan los nombres anteriores al traslado.
            if file.name=='capital.sha256':
                src=Path.home()/key
            elif key.startswith('research-data/LAB-003/'):
                src=D/key.removeprefix('research-data/LAB-003/')
            else:
                src=Path(key)
            assert hashlib.sha256(src.read_bytes()).hexdigest()==digest,src
    ini=pd.read_csv(D/'episodios.csv')
    d=pd.read_csv(D/'ext297/episodios.csv')
    assert list(ini.alert_id)==list(range(35,290))
    assert list(d.alert_id)==list(range(35,298))
    pd.testing.assert_frame_equal(ini.iloc[:-1],d.loc[:len(ini)-2,ini.columns],check_dtype=False,rtol=1e-9,atol=1e-8)
    assert ini.iloc[-1].clase=='Indeterminada' and ini.iloc[-1].m1_contiguos==5
    assert d.duplicada.sum()==1 and d[d.duplicada].alert_id.item()==195
    assert not d[d.ej_estado.isin(['failed','unlinked','blocked'])].ej_pos_id.notna().any()
    assert d.ej_estado.value_counts().to_dict()==dict(closed=150,open=3,failed=56,blocked=12,unlinked=42)
    assert d.cobertura.value_counts().to_dict()=={'Completa':231,'Parcial':29,'Indeterminada':3}
    assert d.clase.value_counts().to_dict()=={'Oportuna':128,'Prematura':55,'Baja calidad':58,'Tardía':8,'Indeterminada':14}
    assert not d.ia_en_t0.fillna(0).any()
    estudio.CUT=pd.Timestamp('2026-12-14 12:43')
    frames={s:read_td(s,True) for s in d.symbol.unique()}
    for a in d.itertuples():
        t=pd.Timestamp(a.t0);f=frames[a.symbol]
        assert t+int(a.m1_contiguos)*MIN<=pd.Timestamp(a.corte_mercado_utc)
        assert (a.ancla_ok and a.m1_contiguos>=30)==(a.clase!='Indeterminada')
        if a.clase=='Indeterminada':continue
        p=.01 if 'JPY' in a.symbol else .0001
        s=1 if a.direction=='BUY' else -1
        z=[round((f.at[t+i*MIN,'close']-a.price)*s/p-1,7) for i in range(1,31)]
        assert abs(max(z)-a.mejor_30)<1e-6 and abs(max(0,-min(z))-a.mae_30)<1e-6
        k=next((j for j in range(2,31) if min(z[j-2:j])>0),None)
        if k:
            expect='Oportuna' if k<=10 and min(z[:k])>=-a.atr_pips else 'Prematura'
            assert a.persist_min_30==k
        else:expect='Tardía' if a.consumido>=1 else 'Baja calidad'
        assert expect==a.clase,(a.alert_id,expect,a.clase)
    assert all(d.set_index('alert_id').at[a,'ej_pos_id']==p for a,p in [(272,194),(274,196),(275,197)])
    m=pd.read_csv(R/'confirmaciones.csv')
    assert (m.base_selec-m.solo_base+m.solo_alt==m.alternativa).all()
    assert (m.base_selec+m.sin_confirmar_buenas==m.base).all()
    print('Huellas, 263 filas, 249 trayectorias, 14 indeterminadas, relojes y comparaciones verificados.')
if __name__=='__main__':verify()
