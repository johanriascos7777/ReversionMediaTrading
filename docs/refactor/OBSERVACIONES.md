# Observaciones del trader operando

Una fila por alerta que el trader mire. Hora en Colombia (UTC-5). Veredicto: sirvió, llegó pronto (siguió estirando), llegó tarde, falsa, no la tomé.

| Fecha | Hora | Par | Versión | Dirección | Veredicto | Qué vio en el gráfico | Demo / real |
|---|---|---|---|---|---|---|---|
| 2026-10-19 | 11:18 | EUR/USD | v1 (alert_log 1) | BUY a 1,12079 | pendiente | Caída de 1,1222 a 1,1203 y rebote. Abrió compra en demo a 1,12082, TP 1,12127 (cerca de la EMA 100 de 1 min). La alerta traía el escudo en rojo (sándwich de EMAs) y la zona v2 sin alcanzar: 2,7 ATR de la EMA 100 de 5m contra 6,5 ATR del q75. Llegó 2 min después del reinicio de las 11:17. | demo |
| 2026-10-19 | 11:24 | EUR/USD | v1 (alert_log 2) | BUY a 1,12084 | — | Repetición de la misma compra 5 min después (caso de ELAS-76). No abrió otra operación. | demo |
| 2026-11-25 | 14:48 | EUR/USD | v3 Cascada (alerta hacia las 13:52) | SELL a mano cerca de 1,09806 (21.500 u.) | pendiente; +3,44 USD a las 15:15 | No entró con la alerta. Marcó como línea roja (1,09828) el piso del rango de 5m, que podía pasar de soporte a resistencia. En 1m el precio rompió ese piso y cruzó la EMA 100 de 1m; en 5m y 15m seguía lejos de la EMA 100. Esperó que volviera a la línea (throwback), vio que la respetaba con una vela verde seguida de una roja, y vendió. Primera vez con esta forma de entrar. | demo |

## Patrones que propone el trader

| Fecha | Patrón | Evidencia | Dónde se sigue |
|---|---|---|---|
| 2026-10-19 | Abanico: el estirón termina y el precio vuelve a la EMA 100 cuando 1m y 5m están estirados a la vez y las EMAs 9, 50 y 100 están muy separadas. | Capturas EUR/USD 16, 18 y 19 de octubre (`~/Desktop/emas/rmt-captura-41` a `45`), elegidas después de ver el resultado. | ELAS-77 (idea I-29); misma hipótesis en fable5 RMT-62. |
| 2026-11-25 | Ruptura, regresión y rechazo en 1m después de la alerta: el soporte roto pasa a resistencia, el precio vuelve a tocarlo y una vela lo rechaza ("patrón chartista + pullback + patrón de vela", de sus notas de acción del precio). | Una operación en EUR/USD el 25-nov (fila de arriba). | `day-trader-skill`, F2 (`trader-entry`), medido contra entrar con la alerta. |

## Hallazgos del sistema

| Fecha | Hallazgo | Evidencia | Para qué sirve |
|---|---|---|---|
| 2026-11-25 | La alerta v3 sale tarde en los pares que llegan por REST. Lleva la hora de la vela de 1m que la disparó (`log.createdAt = signal.at`), y la operación automática se abre apenas se procesa. En EUR/USD (websocket) abrió entre 1 y 9 s después; en los demás pares (consulta REST cada 60 s a Twelve Data), entre 90 y 155 s después. Capital.com no es la causa. | `openedAt` frente a `createdAt` en 34 alertas operadas, del 20-oct al 25-nov. | Decisión de la fuente de datos (websocket, REST, plan mayor o cambio de proveedor). |
| 2026-12-07 | Tres operaciones automáticas (#169 USD/JPY, #171 EUR/JPY, #172 GBP/USD, abiertas el 1-dic) desaparecieron de Capital.com con el backend apagado esa noche y quedaron abiertas en la base. El seguimiento lo detectó el 2-dic a las 07:57, pero solo dejó de seguirlas; el bloqueo por par siguió activo y 9 alertas v3 se guardaron sin ir a Telegram ni abrir operación (tabla de abajo). Se cerraron a mano el 7-dic y desde ese día el seguimiento las cierra solo (`closeGoneFromBroker`). | `execution_position.brokerGoneAt` = 2026-12-02 12:57 UTC en las tres; `telegramSuppressedBy` en `alert_log` 244 a 263. | Vigilar que un par no quede en pausa sin operación abierta en el broker. |

## Alertas v3 que no llegaron (2 al 7 de diciembre)

Guardadas sin enviar por el bloqueo de una operación que ya no existía en Capital.com. Hora en Colombia. Resultado del contrato en sombra con precios de Twelve Data, sin broker: son pips, no USD. Tres se resolvieron fuera de los 175 min porque el backend estuvo apagado o llegó el fin de semana; esas no cuentan como resultado del contrato.

| Fecha | Hora | Par | alert_log | Dirección y precio | Bloqueada por | Resultado del contrato |
|---|---|---|---|---|---|---|
| 2026-12-02 | 08:01 | USD/JPY | 244 | SELL a 161,365 | #169 | EMA en 13 min, +21,6 pips |
| 2026-12-02 | 09:03 | USD/JPY | 245 | SELL a 161,252 | #169 | EMA en 19 min, +9,5 pips (tocó el objetivo) |
| 2026-12-02 | 12:40 | GBP/USD | 250 | BUY a 1,30126 | #172 | EMA en 32 min, +6,3 pips (tocó el objetivo) |
| 2026-12-02 | 15:02 | EUR/JPY | 251 | BUY a 174,316 | #171 | Fuera de horizonte: 1111 min, −76,3 pips, tocó el stop (backend apagado) |
| 2026-12-03 | 09:49 | EUR/JPY | 254 | BUY a 173,618 | #171 | EMA en 29 min, +14,1 pips (tocó el objetivo) |
| 2026-12-03 | 17:02 | USD/JPY | 258 | SELL a 160,842 | #169 | Tiempo en 175 min, −5,1 pips, tocó el stop |
| 2026-12-03 | 19:57 | USD/JPY | 259 | SELL a 160,893 | #169 | Fuera de horizonte: EMA en 5407 min, +50,8 pips (fin de semana) |
| 2026-12-03 | 20:27 | GBP/USD | 261 | BUY a 1,29626 | #172 | Fuera de horizonte: EMA en 5377 min, +34,4 pips (fin de semana) |
| 2026-12-07 | 17:19 | EUR/JPY | 263 | SELL a 174,355 | #171 | EMA en 19 min, +4,5 pips (tocó el objetivo) |
