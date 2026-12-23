---
name: rmt-data-audit
description: Audita qué alertas de Cascada v3, aperturas demo, fases, velas y veredictos de IA sirven para una pregunta de investigación en ReversionMediaTrading. Úsala al definir cohortes, reconciliar conteos o detectar fechas, duplicados y resultados incompletos.
---

# ¿Qué se puede medir?

Consulta el [registro](../../../investigacion/memoria/INDEX.md) para localizar el corte y la pregunta. Para una auditoría similar a LAB-001, adapta una copia de [las consultas](../../../investigacion/estudios/LAB-001/LAB-001.sql) en una sesión MySQL local dedicada de solo lectura. Verifica antes el esquema y los límites de ID. Sin base, identifica qué puede acreditarse con los archivos y deja explícita la falta de observaciones actuales. No arranques Nest para consultar datos.

## Reconcilia poblaciones

- Parte de `alert_log.version`. `pending_signal.trade_mode='experimental'` también se escribe en v3. Agrupa primero `execution_position.alert_log_id` y enumera reintentos antes de elegir una apertura. Un rechazo no es una ejecución. Conserva por separado los bloqueos de `features.telegramSuppressedBy`, incluida la marca −1. La ausencia de marca no acredita recepción ni decisión humana.
- Comprueba repeticiones por símbolo, dirección y cierre de vela. Conserva cada ID para auditar el servicio y declara cómo agrupas episodios para inferencia. El filtro de antigüedad y el contrato único por par pueden eliminar disparos antes del log. Indica si el universo son cruces, alertas registradas o entradas.
- Cruza fases y muestras por `position_id` tras agregar cada fuente por separado. Separa `live`, broker, origen, modelo y versión. No unas el diario `trade` por proximidad horaria. Las [auditorías de `/tabla`](../../../docs/AUDITORIAS.md) residen en MySQL y sus capturas en disco local. Desde `NestServer/`, `npm run --silent audit:read -- 307` consulta la operación 307 con las notas, temporalidades y rutas de sus capturas.

## Reconcilia relojes y resultados

- Contrasta `created_at` con `features.contract.deadline` en UTC. Para v3, espera 175 minutos. Usa `pending_signal.opened_at` como aproximación al procesamiento, `execution_position.opened_at` como apertura y `tracking_since` como inicio medido. `copilot.at` fecha el guardado tras intentar notificar. Comprueba la zona de la base antes de convertir. Señala diferencias negativas y vacíos.
- En v3, `minutes_to_ema` mide hasta el fin **por cualquier causa**. Separa `status`, `features.outcome.reason`, motivo del broker y marcas de toque. Marca faltantes, horizontes excedidos, rechazos y terminaciones por broker antes de calcular tasas. Conserva los casos válidos para otras preguntas.
- Para OHLC comprueba origen, hash, cobertura por par, orden, repeticiones, huecos durante mercado abierto y consistencia de máximos y mínimos. Distingue copias crudas y limpias. Verifica el desfase de `historical_candles` con una serie alineada antes de usarla.

Entrega una tabla de inclusión por pregunta, con totales reconciliados, motivos solapados identificados, corte, unidades, fecha de conocimiento de cada variable y dudas pendientes. Deja la consulta o huella en la ficha, sin credenciales ni datos privados.
