# Método, datos y reproducción

[Resultados](RESULTADO.md) · [Seguimiento hasta A297](SEGUIMIENTO.md) · [Plan de clasificación](PLAN.md) · [Plan de validación](validacion/DISENO.md).

## Linaje y autorización de uso

El inventario [LAB-001](../LAB-001/datos.csv) cubre el pasado anterior al registro de v3. Se mantuvo aparte para la réplica. Para las alertas, se consultaron las tablas locales mediante transacciones de lectura, sin arrancar servidor, mover parámetros, autenticar ante el broker ni enviar órdenes. La extracción de mercado, la de ejecución y el corte de precio son instantes distintos. Se conciliaron IDs y rasgos. La apertura de una posición en el panel es el inicio de una solicitud. No se identifica el momento exacto de ejecución o entrega de Telegram.

Twelve Data documenta el [histórico intradía de divisas y sus intervalos](https://support.twelvedata.com/en/articles/5656039-how-to-get-historical-prices). Se solicitó una descarga finita de M1 en UTC por la API histórica, con una credencial local por cabecera y control de cuota. Fueron 56 ventanas iniciales y seis complementarias, sin rotación, sondeo permanente ni conexión a servicios de ejecución. No se enviaron posiciones, datos de cuenta o IDs al proveedor. Para volver a obtenerlas hay que disponer del derecho sobre los símbolos y fechas. Los [términos del proveedor](https://twelvedata.com/terms) condicionan uso, reproducción, almacenamiento y exhibición al plan y acuerdos aplicables. El material es para análisis privado del titular. No se verificaron derechos de publicación externa ni retención indefinida. Antes de compartir gráficos derivados o datos con terceros, comprobar la autorización aplicable. Revisar la retención según el plan. Conservar como memoria los diseños, agregados y huellas.

El contraste de bid y ask utiliza únicamente el historial local ya existente en `~/.cache/day-trader/<PAR>/1m/2026-11-*.json.gz`, desde el día 12. Su esquema marca el inicio con segundos Unix y el cierre mediante bc y ac. La comparación BUY resta ask inicial a bid posterior. SELL resta ask posterior a bid inicial. El control se calcula sobre el precio medio con coste fijo. Son cotizaciones discretas, sin deslizamiento ni garantía de precio ejecutable. No se interpolan horas sin cotización. No se intentó suplir velas faltantes con capturas.

## Reproducción sin conexiones

Python 3.14.6, NumPy 2.5.3, pandas 3.0.6, SciPy 1.18.1, ReportLab 5.1.3 y Node 24.18. Las fuentes del PDF son Arial y Georgia o las alternativas DejaVu en Linux. Trabajar desde la raíz en una copia de investigación con paquetes aislados. El conjunto privado reside en `investigacion/datos-privados/LAB-003`, fuera de Git. Las huellas de las fuentes son `fuentes.sha256`, `capital.sha256` (relativo al directorio personal) y `ext297/fuentes.sha256`. Partir de las instantáneas congeladas de alertas, ejecución, td, ext297 y x4.csv. El análisis de actividad y de inicios necesita además los seis CSV de LAB-002. El EUR/USD 2026 se localiza en `~/Johan/GitHub/django-trading/data/raw/EURUSD_1min_20260101_20261110.csv`. Para obtener el X4 original consultar la [réplica y verificación decimal](../LAB-002/RESULTADO.md).

Los siguientes comandos regeneran derivados locales. No consultan servicios. Los nuevos estudios con otros periodos deben usar otro destino para conservar este corte. La comparación byte por byte de los agregados requiere las mismas versiones y los mismos insumos, incluida la caché.

```bash
lab=investigacion/estudios
python3 -B "$lab/LAB-003/ejecucion/resumen.py"
python3 -B "$lab/LAB-003/estudio.py" --final
python3 -B "$lab/LAB-003/contrastes.py"
python3 -B "$lab/LAB-003/controles.py"
python3 -B "$lab/LAB-003/disponibilidad.py"
python3 -B "$lab/LAB-003/validacion/pruebas.py"
python3 -B "$lab/LAB-003/validacion/validar.py"
python3 -B "$lab/LAB-003/fichas.py"
python3 -B "$lab/LAB-004/actividad.py" --registrada
python3 -B "$lab/LAB-004/robustez.py"
python3 -B "$lab/LAB-005/universo.py"
python3 -B "$lab/LAB-005/sensibilidad.py"
python3 -B "$lab/LAB-003/seguimiento.py"
python3 -B "$lab/LAB-003/fichas.py" --ext297
python3 -B "$lab/LAB-003/verificar.py"
```

El PDF histórico y su generador incluyen casos individuales. Ambos quedan en la carpeta local `investigacion/informes/`. Si hace falta reproducirlo, ejecutar `python3 -B investigacion/informes/generar_lab003.py` únicamente en una copia privada. Los manifiestos originales conservan los nombres de archivo del corte. El verificador resuelve esas rutas sin cambiar las huellas.

Solo como registro del origen, `corte.cjs`, `ejecucion/audita.cjs 289` y `mercado.cjs --descargar` se invocaron con Node para la primera captura, luego con `--ext297` y límite 297 en la segunda. Usan las dependencias locales de NestServer. Esos comandos acceden a fuentes y no forman parte del recálculo anterior. Las entradas se crean con exclusión de sobrescritura. Una consulta a una base cambiante no puede recrear el estado pasado del seguimiento ni garantizar la misma revisión histórica del proveedor.

## Diccionario del consolidado

El CSV de seguimiento añade dos campos de corte al original. Un vacío significa ausencia, no aplicabilidad o imposibilidad de observar la condición. Cero es una medición. Las fechas sin sufijo local se interpretan en UTC. Un pip vale 0,01 con JPY y 0,0001 en el resto. En el CSV, el signo favorable de una compra es positivo hacia arriba y el de una venta positivo hacia abajo.

| Disponibilidad | Campos | Significado |
|---|---|---|
| Al cierre de la señal | alert_id, symbol, direction, t0, t0_cot, price, sesion | Identidad y precio del disparo. COT es UTC menos cinco horas. Asia de 23 a 08 UTC, Europa de 08 a 12, América de 12 a 23 |
| Motor al disparar | ema1, ema5, ema15, atr5, atr_pips, stretch, room, room15, extreme | EMA100 por marco, ATR de Wilder M5 en precio y pips, extremo de elasticidad en 60 cierres, espacio en pips y extremo OHLC de hasta 181 barras |
| Reconstruibles entonces | elasticidad, extension_3h, apertura_abanico, distancia_ema1, dist50, dist50_5, dist50_15, pendiente5, pendiente15 | Espacio M5 dividido por ATR5, distancia al extremo en pips, separación de medias en ATR, cruce firmado M1 en pips, distancia firmada a EMA50 y desplazamientos de EMA100 en seis barras en unidades de ATR5 |
| Trayectoria anterior | edad_extremo, consumido, mom5, eficiencia15, mecha, cruces30, max_impulso_atr | Antigüedad del cierre más adverso en la última hora, recuperación en diez minutos dividida por espacio M5, avance de cinco minutos en ATR, desplazamiento de quince minutos dividido por camino absoluto, mecha de rechazo relativa al rango, cambios de lado en treinta minutos y máximo impulso adverso M1 en ATR |
| Estructura anterior | caja, caja_inferior, caja_superior, caja_ancho_atr, caja_eficiencia, ruptura, reingreso_t0, dist_borde_pips | Extremos de 24 M5 completos terminados una hora antes del último límite M5. Anchura de 2 a 8 ATR de entonces y eficiencia inferior a 0,5. Ruptura y reingreso también se registran para rangos sin esa etiqueta. Retorno al interior tras salida por cierre es una posible falsa ruptura |
| Actividad anterior | vol15, acel, concentracion, autocorr, ritmo, entropia, comun | Raíz media cuadrática de cambios M1 en pips, razón de actividad 10 frente a 50, concentración por bipotencia, correlación de un rezago en 60 cambios, diferencia firmada de dos impulsos de cinco minutos en ATR, entropía de signos y actividad relativa de los otros dos pares del triángulo sin yen. Detalle en LAB-004 |
| Después del disparo | proceso, procesamiento_s, ia_guardada, ia_voto, ia_delay_s, ia_en_t0, bloqueo, post_ema_min, post_zona_min, post_retest_min | Procesamiento y veredicto persistido. Primera pareja del lado favorable de EMA100, primera observación dentro de la caja tras ruptura con EMA favorable, posterior toque del borde con cierre favorable. Confirmaciones observadas hasta diez minutos, retesteo hasta treinta. La condición de EMA puede contar el disparo como primer cierre |
| Evaluación posterior | neto_H, verde_min_H, persist_min_H, persist_H, mae_preverde_H, mae_persist_H, mae_H, mejor_H, min_mejor_H, positivos_H, racha_H, mae_intravela_H, mfe_intravela_H | Movimiento tras coste de un pip. H identifica minutos. Primer positivo, segundo cierre consecutivo positivo, existencia, retrocesos previos y total por cierres, mejor avance, minuto, total y racha de positivos. Extremos OHLC separados sin ordenar máximos y mínimos dentro de la vela |
| Escenarios posteriores | prefijos base_, fija_, ema_, zona_, nueva_, proceso_ | Disparo, dos minutos, confirmación EMA, condición amplia de zona, llegada estricta desde fuera y cierre redondeado hacia arriba tras proceso hasta diez minutos. gastado mide desplazamiento firmado antes de la nueva referencia. ok10 usa diez cierres desde ella y ok30 conserva el límite original. mae10 mide retroceso máximo por cierre y previo indica que la persistencia ya había ocurrido al cambiar la referencia |
| Disponibilidad observada | disp_min, disp_ok, antes_proceso, ema_disp_min, zona_disp_min, ema_disp_ok, zona_disp_ok | Análisis posterior con primer cierre al procesar o después. Para confirmaciones se toma el instante posterior entre proceso redondeado y primera observación. antes_proceso utiliza minutos ya finalizados al procesar, sin redondear hacia arriba. Para incorporar la única demora superior a diez minutos, este control admite hasta veinte |
| Evidencia del broker | ej_*, cap_* | [Diccionario de ejecución y límites](ejecucion/INFORME.md). cap_ identifica el contraste separado de bid y ask del archivo histórico |
| Solo auditoría | status, duracion, deadline, cobertura, motivo, ancla_ok, delta_t0_pips, err_ema*, m1_contiguos, duplicada, corte_mercado_utc, corte_ejecucion_utc | Estado y duración del registro, plazo del contrato, calidad de reconstrucción, discrepancias del proveedor e indicadores, minutos hasta primera ausencia y claves repetidas |
| Etiquetas posteriores | clase, clase_c0, clase_c2, clase_mediana, coste_mediana_par | [Clasificador de investigación](PLAN.md) bajo un pip, cero, dos o mediana del spread de apertura por par de las cerradas iniciales. La mediana contiene información posterior y sirve solo para sensibilidad |

La disponibilidad de rasgos derivados se refiere al momento económico de cierre, no acredita que la API ya hubiese entregado la vela. Los sellos M1 se desplazan un minuto para representar cierre. Se exigen todos los componentes para agregar M5 y M15 y se usan marcos superiores hasta el minuto anterior. No se rellenan cierres faltantes ni se extrapola más allá del viernes a las 17 de Nueva York. Se siguen midiendo precios teóricos aunque haya terminado el contrato. Ni dos cierres consecutivos equivalen a un intervalo continuo en verde ni un precio medio constituye un precio ejecutable. El coste nunca se descuenta dos veces. El protocolo de ajuste solo admite las columnas de la lista explícita de [validación](validacion/DISENO.md), sin indicadores de cobertura, etiquetas ni resultados de ejecución.
