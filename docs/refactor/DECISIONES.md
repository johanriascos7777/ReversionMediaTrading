# Decisiones

## Del trader

| Fecha | Decisión |
|---|---|
| 2026-10-13 | Quitar `/full-revertion`: "no ha sido nada precisa". |
| 2026-10-13 | En `/` quedarse con la lista de pares, el semáforo y la tarjeta de elasticidad. |
| 2026-10-17 | Reactivar el refactor de este repo. Manejar una o dos alertas. Menos indicadores en el frontend. |
| 2026-10-17 | No tocar la tabla del diario de trading ni la sección de uso de llaves de Twelve Data. |
| 2026-10-17 | Usar solo dos llaves de Twelve Data (cuenta tor7dev y una segunda cuenta) y dos pares: EUR/USD y otro. |
| 2026-10-17 | Documentar en Jira lo probado y lo nuevo, y tener un tablero con el plan antes de ejecutar. |
| 2026-10-17 | Probar desde el lunes 2026-10-19 en cuenta demo con las alertas, "hasta nuevo aviso". |
| 2026-10-19 | Pasar de 2 a 5 llaves de Twelve Data (ninguna compartida con fable5 ni con el bot de django-trading) y agregar un tercer par. Deja la elección del par a Claude. |
| 2026-10-19 | Cuenta demo CFD en Capital.com solo para ejecutar operaciones y medir el sistema (no como fuente de precios). El spread extra se resta en el registro. |
| 2026-10-19 | Con una operación abierta en un par no llegan más alertas de ese par a Telegram hasta cerrarla a mano en el panel. |
| 2026-10-19 | Abrir operaciones desde el panel y desde la alerta de Telegram, para cualquier par configurado, con el broker aislado para poder cambiarlo (por ejemplo OANDA en real). |
| 2026-10-19 | Cada alerta abre la operación de inmediato en su par (entrada automática en la demo de Capital.com). |
| 2026-10-19 | Dejar las operaciones abiertas y cerrarlas a mano para medir cuánto tiempo pasa en rojo (holgura) y en verde, y cada cambio, con hora y fecha; con el spread de Capital.com y con 1 pip. |
| 2026-11-12 | Una sola alerta, la nueva v3 · Cascada; apagar v1 y v2. Riesgo de 20 USD por operación. Copiloto de Claude en sombra. Permiso para reiniciar el backend y para descargar 1m de EUR/GBP y GBP/USD (triángulo). |

## Tomadas por Claude el 2026-10-17 (revisables por el trader)

| Decisión | Motivo |
|---|---|
| La v1 es la antigua "Tipo C experimental", con el escudo y el semáforo dentro del mismo mensaje. | Es la que el trader considera más precisa. En la grabación, Peatón y Tipo C · Shield ✓ salían en el mismo instante: un evento, tres mensajes. |
| La v2 es la "Zona de agotamiento" (ELAS-20), marcada como experimental. | Idea nueva: compara el estirón con dónde terminaron los estirones pasados, no con todas las velas. Regla fijada antes de probarla. |
| Segundo par: EUR/GBP. | Las alertas de ejemplo que el trader considera precisas son de EUR/GBP y es un cruce que suele volver a la media. |
| Tercer par (2026-10-19): GBP/USD, no USD/JPY. | Completa el triángulo con EUR/USD y EUR/GBP: deja ver si un estirón de EUR/GBP es del euro o de la libra, y graba desde ya los datos para medir esa idea después. Con 5 llaves cabe un solo par REST más (unos 1.050 créditos de margen). USD/JPY queda para cuando haya 2 llaves libres más. |
| La alerta silenciada por una operación abierta se sigue guardando en `alert_log` (2026-10-19). | El marcador v1/v2 tiene que medir todas las alertas, no solo las que llegan. |
| La operación abierta desde Telegram lleva el SL sugerido por la alerta y no lleva TP (2026-10-19). | El cierre es manual, como pidió el trader; el SL protege si nadie mira. |
| La conexión a Capital.com real queda bloqueada salvo `CAPITAL_ALLOW_LIVE=true` (2026-10-19). | Dinero real: que pasar a real sea un cambio explícito del trader en el `.env`. |
| La entrada automática vale para v1 y v2; con un par ya abierto, la alerta siguiente de ese par no abre otra (2026-10-19). | Una operación por par. Cada operación guarda la alerta que la abrió (`alert_log_id`), así se puede separar el resultado por versión. |
| La entrada automática se enciende y apaga desde el panel y no se puede activar en cuenta real sin `EXECUTION_AUTO_LIVE=true` (2026-10-19). | Dinero real: pasar a real tiene que ser un cambio explícito del trader. |
| Backend en el puerto 8083. | El backend de fable5 corre como servicio en el 8082. |
| El par que va por REST pide velas de 1 minuto (cada 60 s o más según llaves) en vez del precio cada 10 s. | Cada 10 s gastaba 8.640 créditos al día; con 2 llaves hay 1.600. |
| El motor duerme con el forex cerrado aunque `IGNORE_SCHEDULE=true`. | Twelve Data entrega velas de fin de semana; gastan créditos y meten ruido en la EMA. |
| Historial pedido en UTC y la vela que aún no cierra se continúa en vez de inyectarse como cerrada. | Se leía como hora local (desfase de 5 h) y la vela en formación quedaba duplicada. |
| El SL sugerido nunca queda del lado equivocado del precio. | En la grabación salió una VENTA con el SL por debajo de la entrada. |
| Se quitaron: alertas Tipo A, Tipo C normal, Peatón y variantes Shield, avisos SUPER del analizador de consolidación, `POST /notify`, el módulo full-revertion, el motor normal duplicado y cinco páginas del frontend. | De 361 mensajes en dos semanas de grabación a 8 (v1) + 28 (v2). El texto de las páginas quitadas está en `docs/reglas-del-trader/`. |

## Resultados en la grabación (2026-10-05 → 2026-10-16, EUR/USD y EUR/GBP)

MAE = pips en contra después de la alerta hasta tocar la EMA 100 (historial largo) o 24 h. Es una comprobación de funcionamiento, no una validación: son pocas alertas y una sola grabación.

En vivo el `.env` tiene `IGNORE_SCHEDULE=true`: el motor corre las 24 h de lunes a viernes. Los números que valen para la prueba en demo son los de "24 h". Los de "horario" usan el horario COT del código (sin madrugadas ni viernes por la tarde) y sirven para comparar con el código original.

| | Alertas | MAE mediana | MAE p90 | MAE máx | Toca EMA en 4 h |
|---|---|---|---|---|---|
| v1 · Giro (24 h, como en vivo) | 16 | 8,7 | 16,1 | 29,3 | 62 % |
| v2 · Zona (24 h, como en vivo) | 32 | 5,2 | 36,0 | 77,6 | 59 % |
| v1 · Giro (horario) | 8 | 7,6 | 17,6 | 24,7 | 38 % |
| v2 · Zona (horario) | 28 | 7,0 | 38,1 | 75,4 | 57 % |
| (antes) Tipo C normal (horario) | 38 | 3,6 | 6,4 | 41,1 | 74 % |

Con 24 h las alertas v1 no son las 8 de antes más otras 8: solo una coincide, porque procesar también las madrugadas cambia el estado del motor. El viernes 16 la v1 avisó 7 veces la misma compra de EUR/GBP entre las 07:19 y las 09:09 (COT): la primera tuvo 16,9 pips en contra y las últimas entre 8 y 10.

La EMA 100 del motor de la v1 (150 velas) se separó hasta 17,9 pips de la EMA 100 con historial largo (mediana 1,3).

## ELAS-67 y ELAS-68 medidas en la grabación (2026-10-17)

Twelve Data entrega sábados y domingos completos: el 24 % de las barras grabadas. Son cotizaciones sintéticas con velas de 1 minuto pequeñas (0,5 pips contra 1,2 en día hábil) que igual recorren mucho (el sábado 10 de octubre, 62 pips en EUR/USD y 50 en EUR/GBP). Entran en el historial que se carga al arrancar.

| Variante | v1 horario | v1 24 h | v2 24 h |
|---|---|---|---|
| Actual | 8 | 16 | 32 |
| ELAS-68 (vela duplicada al cierre) | 8, las mismas | 16, las mismas | 32 |
| ELAS-67 (sin barras de fin de semana en el historial) | 8: una sale 14 min antes, con 36 pips en contra en vez de 24,7 | 20: una cambia de hora y salen 4 más, todas compras de EUR/GBP la noche del 6 al 7 de octubre, con 25–29 pips en contra | 28 |

Ninguna de las dos se aplica antes de la prueba: ELAS-68 no cambia nada en esta grabación y ELAS-67 la empeora en el único arranque grabado.

## v3 · Cascada (2026-11-12, Claude con el trader)

| Decisión | Motivo |
|---|---|
| Entrada en el cruce de la EMA 100 de 1m con estirón en 1m, 5m y 15m. | Es el patrón de las capturas del trader (EUR/USD 10-nov 04:00). Medido: no acierta más que el azar a la misma distancia (`docs/research/cascada-3tf/RESULTADO.md`), así que la regla no se vende como ventaja. |
| Contrato de salida: stop en el extremo, objetivo al 50 % de la distancia a la EMA 100 de 5m, 175 min. | Fue la única variante pre-registrada que cumplió su criterio en DEV y VAL: recorrido en contra p90 de 35 a 12 pips, peor operación de −117 a −25, ninguna operación de más de 4 h, y neto mejor que aguantar (−0,42 frente a −0,87). |
| Las operaciones de la v3 llevan SL y TP en el broker y el backend las cierra al tocar la EMA de 5m o a los 175 min. | El dolor del trader eran las horas en holgura; antes el cierre era manual y sin TP. |
| El tamaño sale del riesgo (20 USD) y no de `EXECUTION_MAX_SIZE`; tope propio `EXECUTION_RISK_MAX_SIZE` (50.000). | Con stop, el riesgo queda acotado; el tope evita un tamaño absurdo si el stop es muy corto (piso de 3 pips para calcularlo). |
| El copiloto llama a `claude -p` (Opus, sin herramientas, salida JSON con esquema) con la sesión Pro del trader, no a la API. | La API exige compra aparte; Claude Code ya está pagado y da el mismo modelo. Va en sombra hasta tener unas 100 alertas para comparar su veredicto con el resultado. |

## 2026-11-21 — Misión y visión

| Decisión | Motivo |
|---|---|
| La misión y la visión del proyecto quedan en `README.md`, sección "Misión y visión". | El trader quiere que cualquier persona o agente sepa hacia dónde va el alertador. |
| En demo las operaciones se dejan correr a propósito, sin cerrarlas, para medir holgura, tiempo en verde, mejor y peor momento. | Es la medición con la que decidirá, cuando opere a mano, qué alertas tomar y cuánto cobrar. |
| El botón "entro / espero / no entro" y las etiquetas de por qué no entró quedan para cuando pase a manual. | Lo tomó en cuenta, pero no es el momento. |

## 2026-11-26 — Filtro "Origen" en `/tabla`

| Decisión | Motivo |
|---|---|
| La tabla de operaciones tiene columna y filtro "Origen" (manual o automática); los resúmenes siguen el filtro. | En modo manual le interesan solo las que él decide tomar. |
| Con "Manual" se oculta la tabla de alertas; con "Todas" y "Automática" queda como estaba. | En manual era redundante. |
| Las alertas no tomadas se siguen guardando y siguiendo; solo se ocultan. | Quitar el seguimiento cambiaría cuándo sale la siguiente alerta y se perderían datos para comparar. |

## 2026-11-27 — Reinicio sin alertas repetidas (clase B, en demo desde las 00:04)

| Decisión | Motivo |
|---|---|
| Las velas de 1 minuto usadas para precalentar el motor v3 ya no generan señales. | Un reinicio repitió la señal de GBP/USD (alertas 194 y 195) e intentó abrir dos veces. |
| Se acepta que una señal formada durante el reinicio no llegue, en vez de llegar unos minutos tarde. | Prefiere eso a recibir repetidas o dudosas. |
| Pendiente de decidir qué hacer con las órdenes rechazadas (seguir vigilando la alerta o bloquear el botón "Entrar"). | Primero quiso resolver el reinicio. |

## 2026-11-27 — Saldo de la cuenta demo

| Decisión | Motivo |
|---|---|
| Hacia las 00:39 COT recargó la cuenta demo de Capital.com a 90.000 USD. La última operación anterior es la #135. | Probar si los rechazos "REJECTED" eran por falta de margen. La comprobación está en ELAS-85, con la línea base. |

## 2026-11-30 — v3 Cascada pasa a `main`

| Decisión | Motivo |
|---|---|
| `main` avanzó por fast-forward hasta `feature/v3-cascada` (`5e05e19`), sin commit de merge, con la etiqueta `v3-cascada-2026-11-30`. No cambió ninguna alerta: es el mismo código que ya corría. | El trader quiere tener en `main` la versión con la que opera. |
| `mejorar-algoritmo` y `refactor/alertas-v1-v2` ya estaban contenidas en `main`; borrarlas queda a su criterio. | Ya no tienen nada propio. |
