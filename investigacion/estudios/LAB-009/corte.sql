SELECT id aid, status, minutes_to_ema minutes, touched_at, features->>'$.outcome.exitPrice' exitprice
FROM alert_log WHERE version='v3' AND id<=400 ORDER BY id;
