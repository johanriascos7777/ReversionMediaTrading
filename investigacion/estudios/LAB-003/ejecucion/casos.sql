-- MySQL 8. Usar solo en una conexión local de lectura con la base ya seleccionada.
START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;

-- Verifica los dos espacios de identificación y el cierre M1 de las capturas.
SELECT a.id AS alerta, p.id AS operacion, a.symbol, a.direction,
       DATE_SUB(a.created_at, INTERVAL 5 HOUR) AS senal_cot,
       DATE_SUB(s.opened_at, INTERVAL 5 HOUR) AS proceso_cot,
       DATE_SUB(p.opened_at, INTERVAL 5 HOUR) AS solicitud_cot,
       a.price AS senal_px, p.open_price, p.entry_spread,
       a.features->>'$.ema1' ema1, a.features->>'$.ema5' ema5,
       a.features->>'$.ema15' ema15, a.features->>'$.atr5' atr5,
       a.features->>'$.stretchAtr5' pico, a.features->>'$.roomPips' espacio,
       a.features->>'$.extreme' extremo, a.features->>'$.contract.quoteToUsd' conversion,
       p.size AS unidades, p.status AS estado
FROM alert_log a LEFT JOIN execution_position p ON a.id=p.alert_log_id
LEFT JOIN pending_signal s ON s.id=a.pending_signal_id
WHERE a.version='v3' AND (p.id IN(194,196,197) OR a.id IN(194,196,197))
ORDER BY a.id;

SELECT position_id,seq,state,started_at,last_seen_at,extreme_pnl,extreme_at,gap_sec
FROM execution_pnl_phase WHERE position_id IN(194,196,197) AND model='capital'
ORDER BY position_id,seq;

-- Línea inferior estimada en la captura M1. Los precios de compra y venta son distintos.
SELECT MIN(CASE WHEN offer>1.29046 THEN s.at END) AS primer_offer_superior_utc,
       MIN(CASE WHEN bid>1.29046 THEN s.at END) AS primer_bid_superior_utc,
       MIN(CASE WHEN pnl_capital>0 THEN s.at END) AS primer_verde_muestreado_utc
FROM execution_pnl_sample s WHERE position_id=196;

SELECT position_id, s.at,bid,offer,pnl_capital FROM execution_pnl_sample s
WHERE position_id=196 AND s.at BETWEEN '2026-12-11 04:50:00' AND '2026-12-11 05:10:00' ORDER BY s.at;

-- Descomposición de fases frente a muestras y tiempo sin lectura.
WITH fases AS (
  SELECT position_id, MAX(state='green') AS en_fases, SUM(gap_sec) AS huecos,
         MAX(last_seen_at) AS ultima FROM execution_pnl_phase WHERE model='capital' GROUP BY position_id
), muestras AS (
  SELECT position_id, MAX(pnl_capital>0) AS en_muestras FROM execution_pnl_sample GROUP BY position_id
)
SELECT en_fases,en_muestras,COUNT(*) n,SUM(TIMESTAMPDIFF(SECOND,f.ultima,p.closed_at)>60) cola,
       SUM(huecos>0) con_huecos, SUM(TIMESTAMPDIFF(SECOND,f.ultima,p.closed_at)>60 AND huecos>0) ambas
FROM execution_position p JOIN fases f ON f.position_id=p.id JOIN muestras m ON m.position_id=p.id
JOIN alert_log a ON a.id=p.alert_log_id WHERE a.version='v3' AND a.id<=288
AND p.status='closed' AND p.live=0 AND p.broker='capital' GROUP BY en_fases,en_muestras;

ROLLBACK;
