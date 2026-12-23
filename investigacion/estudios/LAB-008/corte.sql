SELECT p.id, p.size, p.close_price, p.close_reason, p.broker_symbol, p.realized_pnl, p.open_price, p.opened_at, p.closed_at,
 p.direction,p.symbol,p.entry_spread,p.alert_log_id
FROM execution_position p JOIN alert_log a ON a.id=p.alert_log_id
WHERE a.version='v3' AND a.id<=400 AND p.live=0 AND p.broker='capital' AND p.status='closed'
ORDER BY p.id;
SELECT position_id id,at,bid,offer,upl,pnl_capital,pnl_pip1 FROM execution_pnl_sample
WHERE position_id<=320 ORDER BY position_id,at;
