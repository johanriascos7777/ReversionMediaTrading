"""LAB-002. Reproducir con python3 -B replica.py. Solo usa archivos históricos."""
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'docs/research/cascada-3tf'
NEST = ROOT / 'NestServer'
COSTS = {'EUR/USD': 0.8, 'EUR/GBP': 1.2, 'GBP/USD': 1.3}
SEED = 20261214
SAMPLES = 10000
MANIFEST = {Path(row['archivo']).name: row['sha256']
            for row in csv.DictReader((HERE.parent / 'LAB-001/datos.csv').open())}


def source(symbol, year, raw):
    stem = symbol.replace('/', '')
    if year == 2026 and symbol == 'EUR/USD':
        default = Path.home() / 'Johan/GitHub/django-trading/data/raw/EURUSD_1min_20260101_20261110.csv'
        path = Path(os.getenv('LAB002_EURUSD', default)).resolve()
    else:
        suffix = '_full' if symbol == 'GBP/USD' and year == 2025 else ''
        suffix += '_clean' if year == 2025 and not raw else ''
        path = ROOT / 'investigacion/datos-privados' / f'{stem}_1min_{year}{suffix}.csv'
    if hashlib.sha256(path.read_bytes()).hexdigest() != MANIFEST[path.name]:
        raise ValueError(f'Cambió la fuente {path.name}')
    return path


def legacy(path, tmp):
    # El exportador ejecuta cálculos locales al importar. No dejar módulos ni CLI de otro par.
    saved = sys.argv
    sys.path.insert(0, str(ORIGINAL))
    try:
        sys.argv = ['export_fidelity.py', str(path), str(tmp)]
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(str(ORIGINAL / 'export_fidelity.py'))
    finally:
        sys.argv = saved
        sys.path.pop(0)
        for name in ['cascada', 'riesgo']:
            sys.modules.pop(name, None)


def fidelity(g, bars, trades):
    # El Python original bloquea el índice exacto de salida. Medir por separado
    # el efecto de permitirlo y el del tope de tiempo de reloj.
    py = {(i, s): pips for (stamp, s, _, _, pips, _), i in
          zip(g['rows'], bars.get_indexer(pd.to_datetime([r[0] for r in g['rows']], utc=True)), strict=True)}
    assert len(py) == len(g['rows']) and min(i for i, _ in py) >= 0
    ts = {(e['i'], e['s']): e.get('pips') for e in trades}
    assert len(ts) == len(trades)
    both = py.keys() & ts.keys()
    equal = sum(ts[k] is not None and abs(ts[k] - py[k]) < .05 for k in both)
    diffs = sorted(py.keys() ^ ts.keys())
    first = diffs[0] if diffs else None
    out = dict(barras=len(bars), python=len(py), ts=len(ts), comunes=len(both),
               iguales_pips=equal, solo_py=len(py)-len(both), solo_ts=len(ts)-len(both),
               ts_sin_fin=sum(v is None for v in ts.values()),
               primer_desvio_barra=bars[first[0]].isoformat() if first else '',
               primer_motor=('py' if first in py else 'ts') if first else '')
    row = g['k']
    out['atr_cero_pre'] = int((row.a5[:4501] == 0).sum())
    out['atr_cero_post'] = int((row.a5[4501:] == 0).sum())
    for by_clock, field in [(False, 'unicos_reentrada'), (True, 'unicos_reentrada_y_reloj')]:
        selected = set()
        busy = -1
        for i, s in g['idx']:
            if i < busy:
                continue
            selected.add((i,s))
            _, nb, _ = g['r'].sim(i, s, 'X4')
            busy = i + nb
            if by_clock:
                timeout = bars.searchsorted(bars[i] + pd.Timedelta(minutes=175))
                busy = min(busy, timeout)
        out[field] = len(selected ^ ts.keys())
    assert all(np.isclose(e['ema'], row.e5[e['i']], rtol=0, atol=1e-9) for e in trades)
    return out


def load(symbol, year, raw):
    path = source(symbol, year, raw)
    with tempfile.TemporaryDirectory(prefix='lab002-') as td:
        tmp = Path(td)
        g = legacy(path, tmp)
        subprocess.run([NEST/'node_modules/.bin/ts-node', '--project', NEST/'tsconfig.json',
                        '--transpile-only', HERE/'x4.ts', tmp/'bars.csv', symbol, tmp/'ts.json'],
                       check=True, cwd=tmp)
        trades = json.loads((tmp/'ts.json').read_text())
    k = g['k']
    bars = pd.DatetimeIndex(k.t, tz='UTC')
    assert bars.is_monotonic_increasing and not bars.has_duplicates
    assert (bars == bars.floor('min')).all()
    assert np.isfinite([k.o,k.h,k.l,k.c]).all()
    assert ((k.l <= np.minimum(k.o,k.c)) & (np.maximum(k.o,k.c) <= k.h)).all()
    fd = fidelity(g,bars,trades)
    print(symbol, year, path.name, fd, flush=True)
    row_data = []
    for e in trades:
        i, sign = e['i'], -e['s']
        at = bars[i] + pd.Timedelta(minutes=1)
        assert at == pd.Timestamp(e['at'], unit='ms', tz='UTC')
        end = i + 12
        reason = 'completa'
        if end >= len(bars):
            reason = 'fin_de_archivo'
        elif bars[end] - bars[i] != pd.Timedelta(minutes=12):
            ny = at.tz_convert('America/New_York')
            reason = ('fin_de_semana' if ny.weekday() == 4 and
                      (ny.hour, ny.minute) >= (16,49) else 'hueco')
        event = dict(symbol=symbol, year=year, at=at, reason=reason,
                     price=k.c[i], direction="BUY" if sign > 0 else "SELL")
        if reason == 'completa':
            # Precios firmados en pips respecto al precio del cruce.
            advances = np.round((k.c[i:end+1] - k.c[i]) * sign / k.PIP, 8)
            event.update({str(j): x for j,x in enumerate(advances)})
            for j in (2,10):
                # Reducción de la brecha firmada = precio hacia EMA inicial + media hacia precio.
                shift = (k.e5[i] - k.e5[i+j]) * sign / k.PIP
                gap = sign * (k.e5[i] - k.c[i] - k.e5[i+j] + k.c[i+j]) / k.PIP
                assert abs(gap - (advances[j] + shift)) < 1e-7
                event[f'media_{j}'] = shift
                event[f'brecha_{j}'] = gap
            event['td_pre_180'] = bars[i] - bars[i-180] == pd.Timedelta(minutes=180)
        row_data.append(event)
    return pd.DataFrame(row_data), dict(year=year,symbol=symbol,**fd)


def outcomes(a, start, end, costs, ref=None):
    # Redondear antes de aplicar > 0 para que la igualdad al coste jamás sea verde.
    price_at = start if ref is None else ref
    margin = np.round(a[:,start+1:end+1]-a[:,[price_at]]-costs[:,None], 8)
    green = margin > 0
    persist = np.any(green[:,:-1] & green[:,1:], axis=1)
    seen = green.any(axis=1)
    first = np.argmax(green,axis=1)
    before = np.arange(end-start)[None,:] < np.where(seen,first,end-start)[:,None]
    adverse = -np.minimum(np.where(before,margin,0).min(axis=1),0)
    return dict(ok=persist, first=np.where(seen,first+1,np.nan), npos=green.sum(axis=1),
                adverse=adverse, best=margin.max(axis=1), when=margin.argmax(axis=1)+1)


def resample(delta, group):
    _, ids = np.unique(group,return_inverse=True)
    n = np.bincount(ids)
    d = np.bincount(ids,weights=delta)
    draw = np.random.default_rng(SEED).integers(len(n),size=(SAMPLES,len(n)))
    sim = 100*d[draw].sum(axis=1)/n[draw].sum(axis=1)
    loo = 100*(d.sum()-d)/(n.sum()-n)
    return len(n), *np.quantile(sim,[.025,.975]), loo.min(), loo.max()


def compare(keys, data, missing, a, b):
    yes, later = a['ok'], b['ok']
    delta = later.astype(int) - yes.astype(int)
    all_n = len(delta)+missing
    days = (data.at_utc - pd.Timestamp('2024-12-30',tz='UTC')).dt.days.to_numpy()
    w, lo, hi, loo_lo, loo_hi = resample(delta, days//7)
    w2, lo2, hi2, _, _ = resample(delta, days//14)
    return dict(**keys, total=all_n,n=len(delta),faltan=missing,ambos=(yes&later).sum(),
                solo_A=(yes&~later).sum(),solo_B=(~yes&later).sum(),ninguno=(~yes&~later).sum(),
                A=yes.sum(),B=later.sum(),A_pct=100*yes.mean(),B_pct=100*later.mean(),
                delta_pp=100*delta.mean(),semanas=w,ic95_inf=lo,ic95_sup=hi,quincenas=w2,
                ic14_inf=lo2,ic14_sup=hi2,sin_una_min=loo_lo,sin_una_max=loo_hi,
                limite_inf=100*(delta.sum()-missing)/all_n,limite_sup=100*(delta.sum()+missing)/all_n)


def trajectory(keys, outcome):
    first = outcome['first']
    seen = np.isfinite(first)
    return dict(**keys,n=len(first),alguno=seen.sum(),sin_verde=(~seen).sum(),
                primer_min_p50=np.nanmedian(first), cierres_positivos_media=outcome['npos'].mean(),
                max_neto_p50= np.median(outcome['best']),min_al_max_p50=np.median(outcome['when']),
                mae_previa_p50=np.median(outcome['adverse'][seen]),
                mae_previa_p90=np.quantile(outcome['adverse'][seen],.9))


def summarize(d, label, year, symbol, totals, paths, coverage, extra):
    keys = dict(serie=label,year=year,symbol=symbol)
    valid = d[d.reason=='completa'].sort_values('at_utc')
    times = valid.at_utc
    repeated = times.diff() < pd.Timedelta(minutes=12)
    same = valid.groupby('symbol').at_utc.diff() < pd.Timedelta(minutes=12)
    coverage.append(dict(**keys,total=len(d),completas=len(valid),
                         fin_de_semana=(d.reason=='fin_de_semana').sum(),
                         faltantes=(d.reason=='hueco').sum(),fin_csv=(d.reason=='fin_de_archivo').sum(),
                         solapan_previos=repeated.sum(),solapan_par=same.sum(),
                         previo_180_continuo=valid.td_pre_180.sum(),
                         precio_2_media=valid['2'].mean(),precio_2_p50=valid['2'].median(),
                         ema_2_media=valid.media_2.mean(),brecha_2_media=valid.brecha_2.mean(),
                         precio_10_media=valid['10'].mean(),ema_10_media=valid.media_10.mean(),
                         brecha_10_media=valid.brecha_10.mean()))
    advances = valid[[str(j) for j in range(13)]].to_numpy()
    if label == 'principal':
        costs = valid.symbol.map(COSTS).to_numpy()
        for scope, mask in [('completa', np.ones(len(valid),bool)),
                            ('previo180',valid.td_pre_180.to_numpy(dtype=bool))]:
            z, fees = advances[mask], costs[mask]
            a = outcomes(z,0,10,fees)
            trimmed = outcomes(z,2,10,fees,ref=0)
            b = outcomes(z,2,10,fees)
            full = outcomes(z,2,12,fees)
            assert (a['ok'] >= trimmed['ok']).all()
            for name, original, other in [('recorte',a,trimmed), ('precio',trimmed,b),
                                          ('mismo_fin',a,b), ('misma_exposicion',a,full)]:
                extra.append(compare(dict(**keys,contexto=scope,prueba=name),
                                     valid[mask],0,original,other))
    for model, costs in [('C3-04',valid.symbol.map(COSTS).to_numpy()),('pip1',np.ones(len(valid)))]:
        a = outcomes(advances,0,10,costs)
        for end in (10,12):
            b = outcomes(advances,2,end,costs)
            totals.append(compare(dict(**keys,coste=model,fin_B=end),valid,len(d)-len(valid),a,b))
            if model == 'C3-04':
                if end == 10:
                    paths.append(trajectory(dict(**keys,alternativa='A10'),a))
                paths.append(trajectory(dict(**keys,alternativa=f'B{end}'),b))


def check():
    a = np.array([[0,1,1,0,0,0],[0,2,2,2,2,2],[0,-2,-1,1,2,0],[0,2,-1,2,-1,2]])
    cost = np.ones(4)
    assert outcomes(a,0,5,cost)['ok'].tolist()==[False,True,False,False]
    assert outcomes(a,2,5,cost)['ok'].tolist()==[False,False,True,False]
    assert outcomes(a,2,5,cost,ref=0)['ok'].tolist()==[False,True,False,False]
    assert outcomes(a,0,5,cost)['adverse'].tolist()==[1,0,3,0]


def main():
    check()
    totals, paths, coverage, alignment, extra = [], [], [], [], []
    for raw,years in ((False,[2026,2025]), (True,[2025])):
        label = 'crudo' if raw else 'principal'
        parts = []
        for year in years:
            for symbol in COSTS:
                prices, fd = load(symbol,year,raw)
                parts.append(prices)
                alignment.append(dict(serie=label,**fd))
        history = pd.concat(parts,ignore_index=True).rename(columns={'at':'at_utc'})
        for year in years + ([] if raw else ['todos']):
            dy = history if year=='todos' else history[history.year==year]
            for symbol in list(COSTS) + ['todos']:
                d = dy if symbol=='todos' else dy[dy.symbol==symbol]
                summarize(d,label,year,symbol,totals,paths,coverage,extra)
    for rows, name in [(totals,'contrastes'),(coverage,'cobertura'),(alignment,'fidelidad'),(paths,'trayectorias'),(extra,'control')]:
        pd.DataFrame(rows).to_csv(HERE/f'{name}.csv',index=False,float_format='%.5f')


if __name__ == '__main__':
    main()
