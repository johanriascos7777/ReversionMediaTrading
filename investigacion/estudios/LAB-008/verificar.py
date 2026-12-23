"""Recuento por bucles y aritmética decimal sobre insumos privados de LAB-008."""
from decimal import Decimal as D
from datetime import datetime, timedelta
from collections import Counter,defaultdict
from pathlib import Path
import csv
import json
import hashlib

base=Path('investigacion/datos-privados')
b,r=base/'LAB-007',base/'LAB-008'
dt=datetime.fromisoformat
minute=timedelta(minutes=1)

def data(p):
    return json.loads(p.read_text(),parse_float=D)

def records(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def timecheck(t):
    return int((dt(t)-datetime(1970,1,1))//minute)

def wins(pairs, buy, atr):
    bid0,ask0=pairs[0]
    ref=bid0+ask0
    previous=False
    for bid,ask in pairs[1:]:
        delta=(ask+bid-ref)/2 if buy else (ref-ask-bid)/2
        if delta<=-atr:
            return 0
        positive=bid>ask0 if buy else ask<bid0
        if positive and previous:
            return 1
        previous=positive
    return 0

def main():
    with (b/'corte.jsonl').open() as f:
        a={z['aid']:z for z in json.loads(next(f))}
        phases=json.loads(next(f))
    px=defaultdict(dict)
    for f in sorted((r/'precios').glob('*.json')):
        q=data(f)
        for n,_,_,bid,ask in q['data']:
            assert n+1 not in px[q['epic']]
            px[q['epic']][n+1]=(bid,ask)
    metrics=Counter()
    for z in records(r/'alertas.csv'):
        e=a[int(z['aid'])]
        if not z['shape']:
            continue
        s=px[z['symbol'].replace('/','')]
        t=timecheck(z['t'])
        if not all(t+j in s for j in range(31)):
            assert not z['good']
            continue
        p=[s[t+j] for j in range(31)]
        atr=D(e['atr'])
        high=int(2*(p[0][1]-p[0][0])>=atr)
        y=wins(p,z['side']=='BUY',atr)
        assert int(z['good'])==y and int(z['high'])==high
        metrics[high,y]+=1
    assert metrics=={(0,1):165,(0,0):101,(1,1):22,(1,0):42}
    hist=Counter()
    for z in data(r/'replay.json')['results']:
        p=z['forward']
        y=wins(p,z['side']=='BUY',z['atr'])
        hist[int(2*(p[0][1]-p[0][0])>=z['atr']),y]+=1
    assert hist=={(0,1):663,(0,0):391,(1,1):145,(1,0):222}
    act=data(r/'actividad.json')
    opened={x['id']:x for x in act if x['opening'] and x['id']>0}
    ended={x['id']:x for x in act if not x['opening'] and x['id']>0}
    ledger=data(r/'movimientos.json')
    fees=Counter()
    for w in ledger['swaps']:
        stamp=dt(w['at']).replace(minute=0,second=0,microsecond=0)
        i,=[i for i,x in opened.items() if x['epic']==w['epic'] and dt(x['at'])<=stamp<dt(ended[i]['at'])]
        fees[i]+=D(w['size'])
    assert len(fees)==26 and sum(fees.values())==D('-42.97')
    pos={int(z['id']):z for z in records(r/'posiciones.csv')}
    assert len(pos)==len(opened)==len(ended)==240
    greens={model:{p['id'] for p in phases if p['model']==model and p['state']=='green'} for model in ('capital','pip1')}
    assert len(pos.keys()-greens['capital'])==32
    assert len((pos.keys()-greens['capital'])&greens['pip1'])==17
    for i,x in pos.items():
        assert D(x['swaps'])==fees[i] and (not fees[i] or x['sel']=='False')
    cases=records(r/'casos.csv')
    for x in cases:
        i=int(x['id'])
        v=opened[i]
        s=px[v['epic']]
        t=timecheck(x['t'])
        last=False
        arrival=''
        for n in range(1,int(x['last'])+1):
            if t+n not in s or t+n<=timecheck(v['at']):
                last=False
                continue
            bid,ask=s[t+n]
            ok=bid>v['level'] if v['side']=='BUY' else ask<v['level']
            if last and ok:
                arrival=str(n)
                break
            last=ok
        assert arrival==x['seen']
    print('Señales',metrics,'reproducción',hist,'asientos',len(ledger['swaps']),'posiciones',len(pos),'recorridos',len(cases))

if __name__=='__main__':
    main()
