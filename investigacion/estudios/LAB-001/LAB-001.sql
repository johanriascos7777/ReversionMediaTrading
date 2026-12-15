-- MySQL 8, sesión local dedicada. Corte LAB-001. Solo agregados.
START TRANSACTION READ ONLY;

SELECT version, COUNT(*) AS registros, MIN(created_at) AS desde, MAX(created_at) AS hasta,
       COUNT(DISTINCT symbol, direction, created_at) AS claves
FROM alert_log WHERE id <= 288 GROUP BY version ORDER BY version;

SELECT GROUP_CONCAT(id ORDER BY id) AS ids_repetidos
FROM alert_log WHERE version = 'v3' AND id <= 288
GROUP BY symbol, direction, created_at HAVING COUNT(*) > 1;

SELECT account_type, COUNT(*) AS entradas, MAX(opened_at) AS ultima
FROM trade WHERE opened_at < '2026-11-12 16:45:00' GROUP BY account_type;

SELECT p.source, COUNT(DISTINCT p.id) AS posiciones, COUNT(s.id) AS muestras
FROM execution_position p JOIN alert_log a ON a.id = p.alert_log_id
LEFT JOIN execution_pnl_sample s ON s.position_id = p.id
WHERE a.version = 'v3' AND a.id <= 288 AND p.live = 0 AND p.broker = 'capital' AND p.status = 'closed'
GROUP BY p.source ORDER BY p.source;

-- Una fila por alerta aunque se reintente. Conservar incidencias y categorías excluyentes.
WITH intentos AS (
  SELECT alert_log_id, COUNT(*) AS n, SUM(status = 'failed') AS fallos,
         SUM(status = 'closed' AND live = 0 AND broker = 'capital') AS demo
  FROM execution_position WHERE alert_log_id <= 288 GROUP BY alert_log_id
)
SELECT CASE
         WHEN i.n > 1 THEN 'reintentos'
         WHEN i.demo = 1 THEN 'demo cerrada'
         WHEN i.fallos = 1 THEN 'fallida'
         WHEN i.n IS NOT NULL THEN 'otra posicion'
         WHEN JSON_CONTAINS_PATH(a.features,'one','$.telegramSuppressedBy') THEN 'bloqueada'
         ELSE 'sin posicion ni bloqueo'
       END AS grupo, COUNT(*) AS n, SUM(a.status = 'broker') AS fin_broker,
       SUM(a.minutes_to_ema <= 1) AS hasta_1m, SUM(a.minutes_to_ema > 175) AS fuera
FROM alert_log a LEFT JOIN intentos i ON i.alert_log_id = a.id
WHERE a.version = 'v3' AND a.id <= 288 GROUP BY grupo ORDER BY grupo;

SELECT status, COUNT(*) AS n, COUNT(minutes_to_ema) AS con_duracion,
       COUNT(CASE WHEN minutes_to_ema <= 240 THEN 1 END) AS marcador_4h,
       COUNT(CASE WHEN minutes_to_ema <= 175 THEN 1 END) AS dentro_175,
       COUNT(CASE WHEN minutes_to_ema > 175 THEN 1 END) AS fuera
FROM alert_log WHERE version = 'v3' AND id <= 288 GROUP BY status ORDER BY status;

-- pending_signal.opened_at aproxima el procesamiento. No acredita entrega.
SELECT a.symbol, COUNT(*) AS n, COUNT(s.id) AS vinculadas,
       MIN(TIMESTAMPDIFF(SECOND,a.created_at,s.opened_at)) AS minimo,
       MAX(TIMESTAMPDIFF(SECOND,a.created_at,s.opened_at)) AS maximo
FROM alert_log a LEFT JOIN pending_signal s ON s.id = a.pending_signal_id
WHERE a.version = 'v3' AND a.id <= 288 GROUP BY a.symbol ORDER BY a.symbol;

-- El retraso incluye todo el trayecto hasta la apertura registrada.
WITH demoras AS (
  SELECT a.symbol, TIMESTAMPDIFF(SECOND, a.created_at, p.opened_at) AS segundos
  FROM alert_log a JOIN execution_position p ON p.alert_log_id = a.id
  WHERE a.version = 'v3' AND a.id <= 288 AND p.live = 0 AND p.broker = 'capital'
    AND p.status = 'closed' AND p.source = 'auto'
)
SELECT symbol, COUNT(*) AS n, MIN(segundos) AS minimo, MAX(segundos) AS maximo,
       SUM(segundos > 60) AS mas_60s FROM demoras GROUP BY symbol ORDER BY symbol;

-- La fecha ISO de persistencia del copiloto incluye milisegundos.
WITH ia AS (
  SELECT id, features->>'$.copilot.verdict.decision' AS voto,
         STR_TO_DATE(LEFT(features->>'$.copilot.at',23),'%Y-%m-%dT%H:%i:%s.%f') AS guardado
  FROM alert_log WHERE version = 'v3' AND id <= 288
), posiciones AS (
  SELECT alert_log_id, MIN(opened_at) AS apertura FROM execution_position
  WHERE status = 'closed' AND live = 0 AND broker = 'capital' GROUP BY alert_log_id
)
SELECT voto, COUNT(*) AS alertas, COUNT(guardado) AS con_fecha, COUNT(apertura) AS con_apertura,
       COUNT(CASE WHEN guardado > apertura THEN 1 END) AS guardadas_despues
FROM ia LEFT JOIN posiciones p ON p.alert_log_id = ia.id GROUP BY voto ORDER BY voto;

-- Un registro por posición y modelo. Marcar ausencias antes de contar verde.
-- El tramo de 60 s es exploratorio. Se excluye el primer tramo porque su inicio
-- puede ser retrospectivo. Se mide hasta la última lectura de la fase.
WITH modelos AS (
  SELECT 'capital' AS modelo UNION ALL SELECT 'pip1'
), base AS (
  SELECT p.id, COALESCE(p.tracking_since,p.opened_at) AS inicio, m.modelo
  FROM alert_log a JOIN execution_position p ON p.alert_log_id = a.id CROSS JOIN modelos m
  WHERE a.version = 'v3' AND a.id <= 288 AND p.live = 0 AND p.broker = 'capital' AND p.status = 'closed'
), trayectos AS (
  SELECT b.id, b.modelo, COUNT(f.seq) AS fases, SUM(f.gap_sec) AS huecos,
         MIN(CASE WHEN f.state = 'green' THEN TIMESTAMPDIFF(SECOND,b.inicio,f.started_at) END) AS primero,
         MAX(CASE WHEN f.state = 'green' AND f.gap_sec = 0 AND f.seq > 1
                  THEN TIMESTAMPDIFF(SECOND,f.started_at,f.last_seen_at) ELSE 0 END) AS tramo
  FROM base b LEFT JOIN execution_pnl_phase f ON f.position_id = b.id AND f.model = b.modelo
  GROUP BY b.id,b.modelo
)
SELECT modelo, COUNT(*) AS posiciones, SUM(fases > 0) AS seguidas,
       COUNT(primero) AS verde, SUM(fases > 0 AND primero IS NULL) AS sin_verde,
       SUM(huecos > 0) AS con_huecos, SUM(huecos > 0 AND primero IS NULL) AS sin_verde_con_huecos,
       SUM(primero BETWEEN 0 AND 300) AS hasta_5m, SUM(primero BETWEEN 0 AND 600) AS hasta_10m,
       SUM(primero < 0) AS negativos, SUM(tramo >= 60) AS tramo_60s
FROM trayectos GROUP BY modelo ORDER BY modelo;

-- Holgura y mejor momento registrados, condicionados a verde observado y sin huecos marcados.
WITH fases AS (
  SELECT p.id, f.seq, f.state, f.extreme_pnl,
         TIMESTAMPDIFF(SECOND, COALESCE(p.tracking_since,p.opened_at),f.started_at) AS desde,
         TIMESTAMPDIFF(SECOND, COALESCE(p.tracking_since,p.opened_at),f.extreme_at) AS instante,
         MIN(CASE WHEN f.state = 'green' THEN f.seq END) OVER (PARTITION BY p.id) AS primer_verde,
         SUM(f.gap_sec) OVER (PARTITION BY p.id) AS huecos
  FROM execution_position p JOIN alert_log a ON a.id = p.alert_log_id
  JOIN execution_pnl_phase f ON p.id = f.position_id AND f.model = 'capital'
  WHERE a.version = 'v3' AND a.id <= 288 AND p.live = 0 AND p.broker = 'capital' AND p.status = 'closed'
), por_posicion AS (
  SELECT id, MIN(CASE WHEN seq = primer_verde THEN desde END) AS espera,
         MAX(extreme_pnl) AS mejor
  FROM fases WHERE primer_verde IS NOT NULL AND huecos = 0 GROUP BY id
), hitos AS (
  SELECT p.id,p.espera, MIN(f.instante) AS hasta_mejor
  FROM por_posicion p JOIN fases f ON f.id = p.id AND f.extreme_pnl = p.mejor AND f.state = 'green'
  GROUP BY p.id,p.espera
), rangos AS (
  SELECT COUNT(*) OVER () AS n, espera,hasta_mejor,
         ROW_NUMBER() OVER (ORDER BY espera) AS r1,
         ROW_NUMBER() OVER (ORDER BY hasta_mejor) AS r2
  FROM hitos
)
SELECT MAX(n) AS n, AVG(CASE WHEN r1 BETWEEN FLOOR((n+1)/2) AND CEIL((n+1)/2) THEN espera END) AS mediana_verde_s,
       AVG(CASE WHEN r2 BETWEEN FLOOR((n+1)/2) AND CEIL((n+1)/2) THEN hasta_mejor END) AS mediana_mejor_s
FROM rangos;

ROLLBACK;
