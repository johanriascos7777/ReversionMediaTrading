"""Adaptador M1 de las seis series de LAB-002. Requiere los datos locales."""
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
import pandas as pd

J = Path(__file__).resolve().parent
V = J.parents[1]/'datos-privados/LAB-009'
V.mkdir(mode=0o700, parents=True, exist_ok=True)
sys.path.insert(0, str(J.parent/'LAB-002'))
from replica import source

def prices(symbol, year):
    b = pd.read_csv(source(symbol, year, False), float_precision='round_trip')
    b.index = pd.to_datetime(b.pop('datetime'))
    ny = b.index.tz_localize('UTC').tz_convert('America/New_York')
    d, h = ny.weekday, ny.hour
    b = b.loc[~(((d==4)&(h>=17))|(d==5)|((d==6)&(h<17)))].copy()
    assert b.index.is_unique and b.index.is_monotonic_increasing
    assert np.isfinite(b.values).all() and (b.values > 0).all()
    assert (b.high >= b[['close','open']].max(axis=1)).all()
    assert (b.low <= b[['close','open']].min(axis=1)).all()
    b.index += pd.Timedelta(minutes=1)
    return b

def middle(symbol):
    manifest = V.parent/'LAB-008/origen-cache.sha256'
    assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='d0b858245f1473710416c508ace527b214e75d0b46f35dc07a87b9f6934f9fab'
    rows = []
    for line in manifest.read_text().splitlines():
        digest, name = line.split('  ')
        if '/'+symbol.replace('/','')+'/' not in name: continue
        raw = (Path.home()/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        for r in json.loads(gzip.decompress(raw)):
            if all(r['a'+k]>=r['b'+k]>0 for k in 'ohlc'):
                rows.append([r['t']]+[(r['a'+k]+r['b'+k])/2 for k in 'ohlc'])
    b = pd.DataFrame(rows,columns=['at','open','high','low','close'])
    b.index = pd.to_datetime(b.pop('at'),unit='s')+pd.Timedelta(minutes=1)
    assert b.index.is_unique and b.index.is_monotonic_increasing
    return b

def market_bars(symbol,year):
    return middle(symbol) if year=='media' else prices(symbol,year)

def batches():
    for year in (2025,2026):
        for symbol in ('EUR/GBP','EUR/USD','GBP/USD'):
            yield symbol,year,V/(symbol.replace('/','')+'_'+str(year)+'.json')

    for symbol in ('EUR/GBP','EUR/USD','GBP/USD','EUR/JPY','GBP/JPY','USD/JPY'):
        yield symbol,'media',V/(symbol.replace('/','')+'_media.json')

if __name__=='__main__':
    for symbol,year,path in batches():
        b = market_bars(symbol,year)
        opening_ms = b.index.as_unit('ms').asi8 - 60000
        data = np.column_stack([opening_ms,b[['open','high','low','close']].values]).astype('<f8')
        r = subprocess.run(['node','--disable-warning=ExperimentalWarning',J/'replay.cjs',symbol],
                           input=data.tobytes(),stdout=subprocess.PIPE,check=True)
        path.write_bytes(r.stdout)
        a = json.loads(r.stdout)
        print(symbol,year,len(b),a['warm'],len(a['rows']),flush=True)
