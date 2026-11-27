# Pendientes

## Clase B (cambian comportamiento: demo y aprobación antes de aplicar)

| Anotado | Qué pasa | Evidencia |
|---|---|---|
| 2026-11-26 | Un intento de apertura fallido cierra el seguimiento v3 de la alerta. Una entrada manual posterior no tiene salida por EMA ni por 175 min, la columna "Contrato" queda con el resultado de un minuto y el par queda libre para otra alerta. Con `brokerStop: false`, además, la orden va sin stop en el broker. | `positionEnded` en `alerts.service.ts` trata una posición `failed` como terminada. Alertas 123–128 y 193. |
| 2026-11-26 | Reiniciar el backend pocos minutos después de una señal puede emitirla otra vez, con otro intento de apertura automática. | Alertas 194 y 195 (GBP/USD, señal de las 23:29 COT) tras el reinicio de las 23:31; operaciones 132 y 133, ambas rechazadas. La causa se deduce de las horas y de `CASCADE_MAX_SIGNAL_AGE_MIN = 4`; no se reprodujo. |
| 2026-11-26 | Capital.com rechaza órdenes porque el objetivo ya quedó del lado equivocado del precio (`error.invalid.takeprofit.maxvalue`). | Operaciones 126, 127, 132 y 133. Falta medir cuántas de las fallidas son por esto. |

## Medición en `/tabla`

| Anotado | Qué pasa |
|---|---|
| 2026-11-26 | "Tomadas" contra "dejadas" no es comparable: cuando cierra el broker, el contrato de la tomada se corta ahí; el de la dejada sigue hasta la EMA o los 175 min. |
| 2026-11-26 | "Resultado real de las cerradas" usa el último valor observado cuando el broker no dio resultado (operación 22); la tabla de alertas la omite, por eso los totales no cuadran. |
| 2026-11-26 | La tabla lee los últimos 200 intentos, incluidos los fallidos (van 133). Al pasar de 200 las operaciones más antiguas, entre ellas las manuales, dejan de salir. |
