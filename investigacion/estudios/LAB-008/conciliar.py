"""Conciliación de movimientos y ejercicios de coste para 240 posiciones demo."""
from decimal import Decimal
from precios import *


def ledger(db):
    loc,samples=lines(R/'local.jsonl')
    act=read(R/'actividad.json')
    tx=read(R/'movimientos.json')
    trades={a['id']:a for a in tx['trades']}
    pnl={a['id']:a for a in loc}
    opens={a['id']:a for a in act if a['opening']}
    ends={a['id']:a for a in act if not a['opening']}
    assert set(trades)==set(db.index)==set(pnl) and len(trades)==len(tx['trades'])==240
    assert len(opens)+len(ends)==len(act)
    assert len(ends)==tx['counts']['TRADE'] and len(tx['swaps'])==tx['counts']['SWAP']
    assert all(x['currency']=='USD' and x['status']=='PROCESSED' for x in tx['trades']+tx['swaps'])
    cuts={}
    hours=pd.date_range('2026-11-12 22:00','2026-12-21 22:00',freq='D')
    for i,close in ends.items():
        op=opens.get(i)
        start=T(op['at']) if op else T('2026-11-12')
        end=T(close['at'])
        if i>0:
            p=pnl[i]
            assert op and op['side']==p['direction'] and p['broker_symbol']==op['epic']==close['epic']==trades[i]['epic']
            assert abs(float(p['open_price'])-op['level'])<1e-8
            assert abs((end-T(trades[i]['at']))/S)<60
            if p['realized_pnl'] is not None:
                assert Decimal(p['realized_pnl'])==Decimal(trades[i]['size'])
            db.loc[i,'tx']=float(trades[i]['size'])
            db.loc[i,'open_api']=start
            db.loc[i,'end_api']=end
            db.loc[i,'realizado_local']=p['realized_pnl'] is not None
            db.loc[i,'qty']=float(p['size'])
            db.loc[i,'fill']=float(op['level'])
        for cut in hours[(hours>=start)&(hours<end)]:
            key=(close['epic'],cut)
            assert key not in cuts
            cuts[key]=i
    links=[]
    for x in tx['swaps']:
        at=T(x['at'])
        cut=at.normalize()+pd.Timedelta(hours=22)
        assert 0<=(at-cut)/S<300
        i=cuts.pop((x['epic'],cut))
        assert i in db.index
        first=db.loc[i,'start']+db.loc[i,'first']*S if pd.notna(db.loc[i,'first']) else pd.NaT
        links.append(dict(id=i,cut=cut,record=at,amount=float(x['size']),symbol=db.loc[i,'symbol'],
                          side=db.loc[i,'side'],weekend=int(cut.weekday()>4),
                          first_before=int(first<cut),first_after=int(first>=cut),marked=int(db.loc[i,'sel'])))
    print('Cortes sin asiento',cuts)
    h=pd.DataFrame(links).sort_values(['cut','id'])
    write(h,'ajustes.csv',True)
    db['swaps']=h.groupby('id').amount.sum().reindex(db.index,fill_value=0).round(2)
    db['n_swaps']=h.groupby('id').size().reindex(db.index,fill_value=0)
    db['after_fees']=(db.tx+db.swaps).round(2)
    db['change_sign']=db.tx.gt(0)!=db.after_fees.gt(0)
    f=db[db.n_swaps.gt(0)]
    print('Posiciones con ajuste',len(f),'cambios de signo',int(f.change_sign.sum()),
          'marcadas',int(f.sel.sum()),'ajustes registrados',len(h))
    print('Mayor diferencia hora de cierre oficial y TRADE',
          max(abs((T(ends[i]['at'])-T(v['at']))/S) for i,v in trades.items()))
    print('Lecturas previas al primer verde o sin verde',h[h.first_before.eq(0)].id.unique())
    print(f[['symbol','side','n_swaps','swaps','tx','after_fees','first','best']].to_string())
    print('Importes',h[h.amount<0].amount.sum(),h[h.amount>0].amount.sum(),h.amount.sum(),
          'fin de semana',h[h.weekend.eq(1)].amount.sum())
    print('En la base',int(db.realizado_local.sum()),'cierres verificables sin diferencia de importe')
    groups=[]
    for key,z in h.groupby(['symbol','side']):
        groups.append(dict(par=key[0],sentido=key[1],posiciones=z.id.nunique(),asientos=len(z),
                           cargos=int(z.amount.lt(0).sum()),abonos=int(z.amount.gt(0).sum()),
                           cargo_usd=z.loc[z.amount.lt(0),'amount'].sum(),abono_usd=z.loc[z.amount.gt(0),'amount'].sum(),
                           neto_usd=z.amount.sum(),findes=int(z.weekend.sum())))
    write(groups,'financiacion.csv')
    return samples,h


def observations(db,samples):
    q=pd.DataFrame([s for s in samples if s['id'] in db.index])
    q['at']=pd.to_datetime(q['at'])
    q=q.astype({x:float for x in ['bid','offer','upl','pnl_capital','pnl_pip1']})
    assert (q.offer>=q.bid).all() and not q.duplicated(['id','at']).any()
    q['spread']=(q.offer-q.bid)/q.id.map(db.symbol.map(pip))
    initial=q.groupby('id').first()
    db['spread_first']=initial.spread
    db['first_at']=initial['at']
    db['last_sample']=q.groupby('id')['at'].max()
    db['spread_max']=q.groupby('id').spread.max()
    db['spread_med']=q.groupby('id').spread.median()
    db['first_h']=db.first_at.dt.hour
    print('Muestras',len(q),'upl',q.upl.count(),'discrepancias de spread',
          int(((db.spread_first-db.spread).abs()>1e-5).sum()))
    print('Primera muestra desde apertura API en segundos', ((db.first_at-db.open_api)/S).describe().round(1).to_dict())
    db['green_sample']=q.groupby('id').pnl_capital.max().gt(0)
    db['positive']=db['first'].notna()
    db['pip1positive']=db.p_first.notna()
    db['run60']=db.run.ge(60)
    db['caro']=db.cost.ge(.50-EPS)
    db['late_contract']=np.where(db['first']+db.delay<=10500,0,
                            np.where((db['last']+db.delay>=10500)&db.gap.eq(0),1,np.nan))
    print(pd.crosstab(db.positive,db.pip1positive))
    print('Cambio a un pip, casos elegidos')
    print(db.loc[db.sel,['symbol','side','spread','spread_max','first','p_first','run','p_run','swaps']].round(2).to_string())
    # Precio de la primera muestra y signo de UPL, a modo de control independiente.
    direction=q.id.map(db.side.map(sign))
    compare=direction*(np.where(direction>0,q.bid,q.offer)-q.id.map(db['fill']))
    print('Signo P&L y cotización',int((compare.gt(1e-8)!=q.pnl_capital.gt(0)).sum()),'sin verde en muestra',int((~db.green_sample).sum()))
    print('Diferencia entre hora final y hora de Capital >60s',((db.end-db.end_api).abs()>60*S).sum())
    print('Sin saldo de cierre en local',db.index[~db.realizado_local.astype(bool)].tolist())
    spreads=[]
    for sym,x in db.groupby('symbol'):
        for label,part in [('todas',x),('22 UTC',x[x.first_h==22]),('otras horas',x[x.first_h!=22])]:
            if len(part)==0:
                continue
            spreads.append(dict(par=sym,hora=label,n=len(part),mediana=part.spread.median(),p90=part.spread.quantile(.9),
                maximo=part.spread.max(),coste_atr=part.cost.median(),altos=part.caro.sum(),sin_verde=(~part.positive).sum(),
                hasta30=part.late30.count(),sin_verde30=part.late30.sum(),sesenta=part.run60.sum(),
                recuperadas_pip1=(~part.positive & part.pip1positive).sum()))
    write(spreads,'spreads.csv')
    for mask in (db.first_h.eq(22),db.first_h.ne(22)):
        z=db[mask]
        print('Primera muestra',len(z),z.spread.median(),z.cost.median(),z.caro.sum(),
              'sin verde',int((~z.positive).sum()),'sin_verde_30',z.late30.sum(),z.late30.count())
    for mask in (db.caro,~db.caro):
        z=db[mask]
        print('Spread inicial', len(z),'sin verde a 30',z.late30.sum(),z.late30.count(),
              'pasan a verde con 1 pip',(~z.positive & z.pip1positive).sum(),
              'pierden verde',(z.positive & ~z.pip1positive).sum(),
              'tramos recuperados',(~z.run60 & z.p_run.ge(60)).sum(),'tramos perdidos',(z.run60 & z.p_run.lt(60)).sum())


def secondary(db,market):
    # Primer par documentado. Los NaN interrumpen la secuencia. No se rellena nunca.
    z=db[db.sel|~db.positive].copy()
    out=[]
    for i,row in z.iterrows():
        epic=row.symbol.replace('/','')
        t=row.t
        end=min(t+1440*M,T('2026-12-22 04:15'))
        friday=t.normalize()+pd.Timedelta(days=(4-t.weekday())%7,hours=22)
        end=min(end,friday)
        x=market[epic].reindex(pd.date_range(t+M,end,freq='min'))
        x.loc[x.index<=row.open_api,:]=NA
        s,u=sign(row.side),pip(row.symbol)
        exitprice=x.bid if s>0 else x.ask
        net=s*(exitprice-row['fill'])/u
        middle=(x.bid+x.ask)/2
        shift=s*(middle-row['fill'])/u
        half=row.spread/2
        hit=two(net.values)
        stop=int(hit) if np.isfinite(hit) else len(net)
        end_pair=t+stop*M
        valid=(x.index>row.open_api)&(x.index<=end_pair)
        holes=x.index[valid&x.bid.isna()]
        daily=holes[(holes.hour==22)&(holes.minute>=1)&(holes.minute<=5)&(holes.weekday<=3)]
        cutoff=t.normalize()+pd.Timedelta(hours=22)
        if cutoff<=row.open_api:
            cutoff+=pd.Timedelta(days=1)
        after=bool(np.isfinite(hit) and end_pair>row.end_api)
        out.append(dict(id=i,closed_at=row.end_api,api_open=row.open_api,entry=row['fill'],symbol=row.symbol,
              side=row.side,verdict=row.verdict,late_contract=row.late_contract,
              t=t,half_td=row.half,continuous=row.ret,brokergreen=row['first'],seen=hit,
              last=(end-t)/M,holes=len(holes),daily=len(daily),other=len(holes)-len(daily),
              first_bar=first(positive(net.values)),ret_flat=two((shift-half).values),
              one=two((shift+half-1).values),gross=two((shift+half).values),
              worst=max(0,-float(net[valid].min())),after_close=after,extra_cut=after and row.end_api<cutoff<=end_pair,
              spread=row.spread,atr=row.atr,run=row.run,p_first=row.p_first,
              swap=row.swaps,recross=first((s*(middle[valid].reindex(x.index)-row.extreme)/u < -EPS).values)))
    g=pd.DataFrame(out)
    write(g,'casos.csv',True)
    print('Casos con seguimiento al plazo o elegidos')
    print(g[g.late_contract.eq(1)|g.verdict.notna()][['id','symbol','half_td','continuous','seen','holes','other','first_bar','one','gross','worst','after_close','extra_cut','recross']].round(2).to_string(index=False))
    notes=[]
    for label,mask in [('sin_fase',g.brokergreen.isna()),('al_plazo',g.late_contract.eq(1)),('marcadas_plazo',g.late_contract.eq(1)&g.verdict.notna())]:
        h=g[mask]
        for kind in ['half_td','continuous','seen','ret_flat','one','gross']:
            net=h[kind]
            notes.append(dict(muestra=label,serie=kind,n=len(h),hasta175=int(net.le(175).sum()),
                             entre176y180=int(net.between(176,180).sum()),despues180=int(net.gt(180).sum()),
                             sin_par_observado=int(net.isna().sum())))
    write(notes,'recorridos.csv')

def main():
    db=pd.read_csv(B/'medidas24.csv',parse_dates=['start','end','t']).set_index('id')
    db['sel']=db.verdict.isin(['peligrosa','no_aprobado'])
    alerts,_,_=lines(B/'corte.jsonl')
    db['extreme']=pd.Series({a['id']:float(a['extreme']) for a in alerts if a['status']=='closed'})
    samples,h=ledger(db)
    observations(db,samples)
    hist=pd.read_csv(R/'alertas.csv').query('opened==1').set_index('id')
    for name in ['spr','goal','ret','shape','high','consumed','price_err']:
        db[name]=hist[name]
    print('Cambio entre la señal y la primera muestra',pd.crosstab(db.high,db.caro))
    print('Primer spread y spread al cierre', (db.spr-db.spread).abs().describe())
    write(db.reset_index(),'posiciones.csv',True)
    secondary(db,prices())

if __name__=='__main__':
    main()
