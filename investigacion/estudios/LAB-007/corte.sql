SELECT a.id aid,a.symbol,a.direction,a.created_at t,a.price,a.features->>'$.ema1' e1,a.features->>'$.ema5' e5,
 a.features->>'$.ema15' e15,a.features->>'$.atr5' atr,a.features->>'$.stretchAtr5' stretch,a.features->>'$.extreme' extreme,
 a.features->>'$.contract.deadline' deadline,a.features->>'$.telegramSuppressedBy' blocked,
 p.id,p.source,p.live,p.broker,p.status,p.open_price entry,p.opened_at,p.tracking_since,p.closed_at,p.entry_spread spread,
 p.close_source,p.realized_pnl,o.status verdict
FROM alert_log a LEFT JOIN execution_position p ON p.alert_log_id=a.id
LEFT JOIN operation_audit o ON o.audit_key=concat('alert-',a.id)
WHERE a.version='v3' AND a.id<=400 ORDER BY a.id,p.id;
SELECT position_id id, model, seq, state, started_at, last_seen_at, ended_at, gap_sec, extreme_pnl, extreme_at
FROM execution_pnl_phase WHERE position_id<=320 ORDER BY position_id, model, seq;
SELECT position_id id,at,bid,offer FROM execution_pnl_sample WHERE position_id<=320 ORDER BY position_id,at;
