# LAB-001 · ¿Qué sabemos del momento de la reversión?

**Diagnóstico al 14 de diciembre de 2026.** Auditoría descriptiva sobre `main` en `feb4428b244179d5cbe5c000c8cf8fd8b096c4d8`. MySQL local en modo de solo lectura, alertas hasta el ID 288. Horas UTC salvo indicación. [Índice y equipo](../../memoria/INDEX.md) · [Consultas](LAB-001.sql) · [Inventario con SHA-256](datos.csv).

**La evidencia más útil está en la trayectoria.** Entre 147 posiciones demo vinculadas a v3, 128 registraron verde con el modelo del broker. Solo 72 lo hicieron en los primeros cinco minutos de seguimiento. Por tanto, 56 tuvieron su primer verde después de ese punto. Falta determinar cuántas de esas esperas se explican por el mercado, el coste o la hora efectiva de apertura. Estos conteos tampoco dicen qué habría ocurrido en las alertas sin posición.

## Qué genera una alerta

1. **Mercado.** [MarketService](../../../NestServer/src/market/market.service.ts) crea un cliente por símbolo y distribuye el estado procesado a los consumidores. [TwelveDataClient](../../../NestServer/src/market/twelveDataClient.ts) admite WebSocket y un respaldo REST ya existente que transforma OHLC M1 en cuatro ticks sintéticos. Su orden depende del color de la vela. No constituye una observación de la secuencia intraminuto.
2. **Cascada v3.** El [motor puro](../../../NestServer/src/cascade/cascadeEngine.ts) comprueba el cruce estricto al cierre M1 de su EMA100. Exige las EMA100 de M1, M5 y M15 ordenadas, un estirón del mismo lado ≥3 ATR14 Wilder de M5 en los últimos 60 cierres M1, al menos 4 pips hasta la EMA de M5 y espacio en la dirección de M15. Un pip vale 0,01 para JPY y 0,0001 para los demás pares estudiados. El extremo incluye la vela actual y las 180 anteriores. El contrato activo impide otro por par. El servicio descarta señales con antigüedad superior a cuatro minutos. La cola de demoras observada exige comprobar la versión histórica de ese filtro.
3. **Panel.** La [elasticidad](../../../NestServer/src/market/marketEngine.ts) usa distancia absoluta a EMA100 sobre una media de rangos verdaderos y percentiles por símbolo y marco. GREEN exige percentil ≥80 y elasticidad entre 1 y 10. El [backtest contextual](../../../NestServer/src/market/backtestEngine.ts) usa EMA y horizonte adaptativo. [La comparación](../../../NestServer/src/market/compareSignal.ts) exige misma dirección y banda proporcional. El 65 % participa en la fusión del semáforo. El detector de pico incluye persistencia y umbral adaptativo. RSI, divergencias, niveles, EMA200 y compresión aportan contexto en [estructura](../../../NestServer/src/structure/structureEngine.ts) y consolidación. Esos filtros no forman parte del predicado de Cascada. Las llamadas activas pasan por `handleCascade`.
4. **Contrato y ejecución.** [AlertsService](../../../NestServer/src/alerts/alerts.service.ts) persiste la señal, comprueba bloqueo, puede intentar la apertura automática y después emitir Telegram y pedir opinión al copiloto. Hay un precio de referencia de stop a 0,5 pips del extremo, objetivo a mitad del espacio M5, toque de EMA5 móvil y plazo de 175 minutos. `CASCADE_STOP_EXIT`, `CASCADE_TARGET_EXIT` y `EXECUTION_BROKER_STOP` gobiernan mecanismos distintos. La configuración histórica completa no figura en cada alerta. Un cierre del broker también puede terminar el seguimiento.
5. **Interfaz.** El [enrutador React](../../../Client/src/AppRouter.tsx) ofrece panel, `/tabla`, diario, calculadora y configuración. No existe actualmente una ruta `/experimental`, aunque el snapshot conserva el alias `experimental`. El [controlador](../../../NestServer/src/execution/execution.controller.ts) limita registros antes de excluir fallos en la tabla. Las [auditorías del trader](../../../Client/src/components/audit/storage.ts) viven en IndexedDB, separadas por API y navegador. No fueron inspeccionadas.

La tabla histórica de motores en AGENTS.md, varias Skills anteriores y parte de [ARQUITECTURA.md](../../../docs/ARQUITECTURA.md) describen otras revisiones. Se conservan para contexto. No se atribuye la configuración de hoy a toda la serie. En v3, `elasticity_m5` almacena el máximo del estirón y `distance_atr` describe la distancia al disparar. Usarlos como sinónimos mezclaría el pasado reciente y el estado actual.

## Poblaciones observadas

En `alert_log` hay 20 registros v1, 14 v2 y 254 v3. V3 cubre del 12 de noviembre a las 16:45 al 11 de diciembre a las 21:52 de 2026. Las 254 filas tienen 253 claves distintas de par, dirección y hora. Los IDs 194 y 195 corresponden a la repetición por reinicio ya [documentada](../../../docs/refactor/DECISIONES.md). Se mantienen ambas para auditar el sistema. Una clave distinta tampoco garantiza un episodio independiente.

| Estado del vínculo v3 | Filas | Qué se puede medir |
|---|---:|---|
| Posición demo Capital cerrada | 147 | Fases observadas. 146 automáticas y una desde Telegram |
| Intento fallido | 53 | Incidente de ejecución. 52 acabaron con causa `broker` y 48 duraron como máximo un minuto |
| Sin posición, con bloqueo | 12 | Supresión registrada, incluidos casos de bloqueo obsoleto |
| Sin posición ni marca de bloqueo | 42 | No consta la decisión humana ni se acredita entrega |
| **Total** | **254** | Registros de alerta, sujetos ya a las reglas de emisión |

**El marcador de toque necesita revisión.** [closeCascade](../../../NestServer/src/alerts/alerts.service.ts) guarda la duración de cualquier resultado en `minutes_to_ema`. [summarize](../../../NestServer/src/alerts/outcomeTracker.ts) cuenta cualquier duración ≤240 como toque en cuatro horas. En el corte, esa condición suma **232** registros, repartidos entre 129 por broker, 63 por tiempo, 3 por objetivo y 37 por EMA. Solo esos 37 llevan fin explícito por EMA dentro de 175 minutos. Los demás podrían haber tocado después. No conocemos la tasa contrafactual de toque. Hay 21 finales posteriores a 175 minutos y un registro expirado sin duración. No usar ese resumen como etiqueta de entrenamiento.

En particular, `positionEnded` acepta un intento fallido como terminado. El [clasificador de la tabla](../../../NestServer/src/execution/tracking/decisions.ts) ya invalida rechazos terminados por broker, pero su límite es 240 minutos. Tampoco iguala la observación de tomadas y dejadas. Cambiar el momento de fin puede cambiar qué señal se permite después. Separar la reproducción de cada episodio de la evaluación del sistema completo.

## Espera, persistencia y mejor momento

El [seguimiento](../../../NestServer/src/execution/tracking/pnl.ts) define verde como P&L estrictamente positivo. `capital` usa la lectura del broker o su cálculo de respaldo. `pip1` ajusta el coste sobre las mismas posiciones. La holgura se mide desde `tracking_since`, con respaldo en `opened_at`. Las ventanas de cinco y diez minutos reflejan cortes ya presentes en la tabla.

| De las mismas 147 posiciones | Capital | Coste modelado de 1 pip |
|---|---:|---:|
| Primer verde observado hasta 5 min | 72 | 89 |
| Primer verde observado hasta 10 min | 93 | 109 |
| Algún verde registrado | 128 | 135 |
| Sin verde registrado | 19 | 12 |
| Con algún hueco marcado | 17 | 17 |
| Sin verde y con huecos | 4 | 2 |
| Algún tramo verde de al menos 60 s bajo criterio conservador | 94 | 102 |

El último corte es exploratorio. Exige fase posterior a la inicial, sin hueco marcado en esa fase y al menos 60 s del inicio a la última lectura verde. Evita atribuir tiempo al inicio reconstruido o al intervalo hasta la lectura roja. No garantiza continuidad entre lecturas ni implica que los demás verdes duraran menos de un minuto. Los recuentos de 5 y 10 minutos reflejan lo registrado con seguimiento desigual. Tratar los cierres tempranos o huecos como fracasos sesgaría una comparación a plazo fijo.

En las **115** posiciones con verde en Capital y sin huecos marcados, la mediana del primer verde fue **4 min 18 s** y la del mejor P&L observado **19 min 15 s** desde el inicio de seguimiento. Son medianas condicionales de dos tiempos distintos. El mejor instante se conoce a posteriori. La diferencia entre ambas medianas no mide duración del verde. No se usó el neto de demo para evaluar la calidad ni se propone cerrar operaciones.

## ¿Alerta prematura o llegada tardía?

| Par | Registros v3 | Del cierre M1 a la creación del pendiente, s | Aperturas automáticas | Del cierre M1 a la apertura, s |
|---|---:|---:|---:|---:|
| EUR/USD | 48 | 1–9 | 30 | 1–9 |
| EUR/GBP | 26 | 89–153 | 10 | 89–149 |
| GBP/USD | 53 | 85–618 | 33 | 85–541 |
| USD/JPY | 34 | 88–154 | 16 | 88–154 |
| GBP/JPY | 53 | 88–155 | 34 | 88–155 |
| EUR/JPY | 40 | 88–155 | 23 | 88–156 |

`alert_log.created_at` representa el cierre teórico. `pending_signal.opened_at` aproxima el procesamiento previo al intento de apertura. Las columnas son rangos sobre poblaciones distintas. El desfase aparece ya al procesar la señal. El historial de [observaciones](../../../docs/refactor/OBSERVACIONES.md) apunta al transporte, pero la separación entre EUR/USD y el resto también separa instrumentos. Una comparación directa entre pares no identifica el efecto causal de REST. La prueba propuesta en [LAB-002](../LAB-002/DISENO.md) varía la demora dentro del mismo episodio.

## ¿Qué aporta la IA?

De 254 registros, 176 tienen veredicto. Hay 109 `no_tomar`, 64 `dudosa` y solo 3 `tomar`. En 78 falta. De las 95 posiciones con veredicto, **94** se guardaron después de la apertura. `copilot.at` se escribe después de intentar enviar el mensaje y no mide recepción. El orden del código sitúa la consulta tras el intento automático. Por ello no es defendible tratar esa opinión como un filtro que ya estaba disponible al abrir.

El [copiloto](../../../NestServer/src/cascade/copilot.ts) recibe contexto de M5 y M15, intentos recientes y un contrato descrito con stop. Los indicadores de salida y el stop efectivo del broker pueden diferir de esa descripción. Para evaluar aportación incremental harían falta instantáneas fechadas de entrada al modelo, versión de instrucciones y modelo, momento de respuesta y cobertura, más un control sencillo con idéntica información y latencia. Mantener separados el veredicto en sombra y la decisión humana.

## Datos, límites y herramientas

- **MySQL.** Hay 16.174 muestras por minuto vinculadas a las 147 posiciones de la cohorte. Solo cubren posiciones observadas. Las fases registran cambios de signo a mayor frecuencia. El diario `trade` tiene 21 entradas demo y 5 reales, todas anteriores a v3. Es contexto cualitativo. `historical_candles` contiene M5 y M15, con indicios de desfase horario. Contrastar sus marcas con precios conocidos antes de alinearlas.
- **M1.** Se inventariaron 10 CSV de `investigacion/datos-privados/`, dos fixtures versionadas y el EUR/USD 2026 externo citado en el estudio. Las series crudas, parciales, combinadas y limpias se solapan. En los CSV sin comprimir revisados no aparecieron marcas duplicadas por archivo, retrocesos de tiempo, nulos ni aperturas o cierres fuera del rango OHLC. Eso no excluye huecos ni errores de precio. Las copias limpias de 2025 tienen 51 filas menos en EUR/USD, 2 menos en EUR/GBP y 16 menos en GBP/USD frente a su archivo completo. Verificar la limpieza por marca de tiempo antes de reutilizarla.
- **Falta decisiva.** EUR/USD M1 termina el 9 de noviembre y los otros dos pares M1 el 11. La cohorte v3 inicia el 12. No hay una serie M1 completa para esa cohorte en el inventario, ni series JPY equivalentes. Los datos de fases y M5 no recuperan la trayectoria M1 previa a la apertura o posterior al cierre. El manifiesto identifica archivos, no reemplaza un respaldo. `investigacion/datos-privados/` y `trader/` están excluidos localmente. Los JSON de trabajo no son una bitácora de todas las decisiones.
- **Investigación previa.** [Siete estudios](../../../docs/research/cascada-3tf/RESULTADO.md) incluyen controles por distancia, reglas de salida, fuerza relativa, sensibilidad al coste y una réplica en 2025. El cruce no mostró una ventaja consistente sobre su control. En la réplica local X4, EUR/USD VAL obtuvo 64,8 % de resultados brutos positivos y −0,55 pips medios tras el coste supuesto de 0,8. El p90 adverso fue 12,1 pips frente a 34,6 de X0. X4 admitió 341 operaciones en VAL y X0 admitió 149 por la regla de ocupación. Es una comparación de políticas. No aísla cómo cambiaría cada entrada individual.
- **Criterio visual.** El [checklist](../../../docs/reglas-del-trader/checklist-de-validacion.md) y la captura CAD/JPY M15 del diario distinguen un rebote cerca del extremo de una entrada tardía tras la EMA50. La [observación del 25 de noviembre](../../../docs/refactor/OBSERVACIONES.md) añade la espera por ruptura, retesteo y rechazo. Son hipótesis potencialmente rivales. Una confirmación puede evitar un primer impulso falso y a la vez consumir recorrido.

## Reproducción

En una sesión dedicada de MySQL 8, con la base local ya seleccionada, ejecutar [LAB-001/LAB-001.sql](LAB-001.sql). La consulta fija el límite de ID y termina con rollback. La base es mutable y no se exportó. El inventario de archivos se obtuvo en la inspección local del mismo día.

Desde la raíz, con las dependencias existentes de NestServer, Node 24.18.0, Python 3.14.6, NumPy 2.5.3 y pandas 3.0.6. La segunda parte necesita el archivo externo del manifiesto.

```bash
out=$(mktemp -d)
(cd NestServer && npm run replay -- "$out/horario.json" 2026-10-05T11:00:00Z 2026-10-17T00:00:00Z --check)
(cd NestServer && npm run replay -- "$out/24h.json" 2026-10-05T11:00:00Z 2026-10-17T00:00:00Z --check --24h)

src="$HOME/Johan/GitHub/django-trading/data/raw/EURUSD_1min_20260101_20261110.csv"
python3 -B docs/research/cascada-3tf/export_fidelity.py "$src" "$out" &&
  (cd NestServer && node_modules/.bin/ts-node --transpile-only test/replay/cascade-fidelity.ts "$out/bars.csv" "$out/x4.csv")
```

- **Regresión de alertas.** Coincidieron las 48 de horario y las 66 de 24 h con sus referencias. [El arnés](../../../NestServer/test/replay/replay-harness.ts) sustituye los servicios y fuerza ambas salidas. Valida los disparos bajo esos supuestos.
- **Fidelidad de resultados.** [Python](../../../docs/research/cascada-3tf/export_fidelity.py) produjo 1.114 operaciones y [TypeScript](../../../NestServer/test/replay/cascade-fidelity.ts) 1.124. Coincidieron 1.106 por hora de barra y lado, de ellas 1.100 con diferencia absoluta inferior a 0,05 pips. Quedaron 8 exclusivas de Python y 18 de TypeScript. La salida normal del comparador no implica igualdad.
- **Discrepancia reproducible.** En la vela EUR/USD de 2026-07-31 20:55 UTC, Python informa 6 barras y −12,5 pips. TypeScript informa 2.885 minutos y −0,3 pips. [riesgo.py](../../../docs/research/cascada-3tf/riesgo.py) cuenta barras disponibles y TypeScript usa plazo de reloj evaluado al siguiente cierre. Un fin de semana los separa. Además, Python omite el índice exacto de liberación y TypeScript puede evaluar otro cruce en ese cierre. No se atribuyen todas las diferencias a una misma causa.

**Decisión de investigación.** Mantener estos datos como evidencia descriptiva. Para inferir calidad del cruce hace falta una trayectoria de mercado común y separada del resultado de ejecución. Registrar el orden intraminuto como desconocido cuando solo haya OHLC. La revisión de este diagnóstico fue interna. No se modificaron indicadores, alertas, ejecución ni bases de datos.
