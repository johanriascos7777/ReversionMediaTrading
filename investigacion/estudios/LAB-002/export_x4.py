"""Transferencia local opcional a LAB-003. Una fila por cierre M1 de X4, UTC."""
import hashlib
import pandas as pd
from replica import ROOT, COSTS, HERE, load

def main():
    dest = ROOT/'investigacion/datos-privados/LAB-003/x4.csv'
    dest.parent.mkdir(parents=True,exist_ok=True)
    info = pd.read_csv(HERE/'fidelidad.csv',dtype={'year':int})
    records = []
    for year in [2025,2026]:
        for symbol in COSTS:
            table, _ = load(symbol,year,False)
            sel = info[(info.serie=='principal') & (info.symbol==symbol) & (info.year==year)]
            assert len(table)==sel.ts.item()
            records.append(table[['symbol','direction','at','price','year']])
    d = pd.concat(records,ignore_index=True).rename(columns={'at':'t0'}).sort_values(['t0','symbol'])
    assert d.t0.max()<pd.Timestamp('2026-11-12 16:45:00',tz='UTC')
    assert not d.duplicated(['t0','symbol']).any()
    assert d.price.gt(0).all()
    print(len(d), d.t0.min(), d.t0.max())
    d.t0 = d.t0.dt.tz_convert('UTC').dt.strftime('%Y-%m-%d %H:%M:%S')
    payload = d.to_csv(index=False).encode()
    if dest.exists():
        if dest.read_bytes() != payload:
            raise FileExistsError('El archivo X4 local ya existe con otra huella')
    else:
        with dest.open('xb') as f:
            f.write(payload)
    print('SHA-256',hashlib.sha256(payload).hexdigest())

if __name__ == '__main__':
    main()
