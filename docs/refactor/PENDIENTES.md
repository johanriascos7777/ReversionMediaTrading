# Pendientes

## Clase B (cambian comportamiento: demo y aprobación antes de aplicar)

| Anotado | Qué pasa | Evidencia |
|---|---|---|
| 2026-11-26 | Un intento de apertura fallido cierra el seguimiento v3 de la alerta. Una entrada manual posterior no tiene salida por EMA ni por 175 min, la columna "Contrato" queda con el resultado de un minuto y el par queda libre para otra alerta. Con `brokerStop: false`, además, la orden va sin stop en el broker. | `positionEnded` en `alerts.service.ts` trata una posición `failed` como terminada. Alertas 123–128 y 193. |
| 2026-11-26 | Capital.com rechaza órdenes porque el objetivo ya quedó del lado equivocado del precio (`error.invalid.takeprofit.maxvalue`). | Al 26-nov: 18 de 45 fallidas son por esto, 26 `REJECTED` sin detalle y 1 otra. |
| 2026-11-26 | Tras un reinicio, las últimas velas de 1 minuto entran dos veces al motor v3 (precalentado y primera consulta REST) y alteran un rato la EMA 100 de 1 minuto. | `warm` y `tick` en `cascadeEngine.ts`; `REST_BARS_PER_POLL = 10`. Deducido del código. |

## Medición en `/tabla`

| Anotado | Qué pasa |
|---|---|
| 2026-11-26 | "Tomadas" contra "dejadas" no es comparable: cuando cierra el broker, el contrato de la tomada se corta ahí; el de la dejada sigue hasta la EMA o los 175 min. |
| 2026-11-26 | "Resultado real de las cerradas" usa el último valor observado cuando el broker no dio resultado (operación 22); la tabla de alertas la omite, por eso los totales no cuadran. |
| 2026-11-26 | La tabla lee los últimos 200 intentos, incluidos los fallidos (van 133). Al pasar de 200 las operaciones más antiguas, entre ellas las manuales, dejan de salir. |

## Respaldo (lo que no está en git)

| Anotado | Qué falta |
|---|---|
| 2026-11-30 | Respaldo periódico de la base MySQL `trading_journal` (alertas, veredictos, operaciones, seguimiento) fuera del Mac mini. Falta decidir dónde y cada cuánto. |
| 2026-11-30 | Copia de los secretos de `NestServer/.env` y `Client/.env` en un gestor de contraseñas. Las plantillas `.env.example` ya listan todas las variables. |
| 2026-11-30 | Copia de `research-data/` (185 MB) y `trader/`. |
