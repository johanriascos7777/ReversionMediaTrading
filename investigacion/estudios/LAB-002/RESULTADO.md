# LAB-002 · Dos minutos de espera y el coste de perder recorrido

**Réplica exploratoria del 14 de diciembre de 2026.** [Diseño original](DISENO.md) · [Plan previo de reproducción](plan.md) · [Control añadido después](control.md) · [Índice](../../memoria/INDEX.md).

**Resultado principal.** Con fecha límite fija, desplazar dos minutos el precio de referencia reduce en 5,85 puntos porcentuales la frecuencia de dos cierres favorables consecutivos. Si se conceden diez minutos de observación a cada alternativa, la diferencia cae a 0,81 puntos a favor del cruce original y el intervalo incluye cero. A igual duración, la espera pierde 842 casos y permite alcanzar el criterio en otros 789. Una media cercana a cero oculta cambios importantes de episodio a episodio.

Se trata de eventos simulados, anteriores a la primera alerta v3 de MySQL. Se excluyen deliberadamente los registros del laboratorio de ejecución. Este análisis no identifica el efecto causal de la latencia del proveedor, la calidad de un filtro de confirmación ni la rentabilidad futura.

## Qué se comparó

- Motor puro X4 de TypeScript en el commit `feb4428b244179d5cbe5c000c8cf8fd8b096c4d8`, con sus dos salidas activadas. La referencia mantiene un contrato por par. La opción B usa la misma lista de disparos, sin volver a construir las oportunidades que podría admitir otra política. Los cierres posteriores se siguen observando aunque el contrato ya haya terminado.
- Seis series M1 de [LAB-001](../LAB-001/datos.csv). En 2025 se usaron EUR/USD y EUR/GBP limpios y GBP/USD completo limpio. En 2026 se utilizaron los archivos que terminan el 9 de noviembre en EUR/USD y el 11 en los otros dos pares. Cada serie empieza de cero con precalentamiento de 4.501 barras disponibles. Se descarta el cierre de divisas desde viernes a las 17 h hasta domingo a las 17 h de Nueva York y se preservan huecos. El resultado de 2025 con datos crudos se entrega aparte. No hay JPY.
- t0 es el cierre de la vela M1 del cruce, un minuto después de la marca del CSV. En esta reproducción el primer tick de la barra siguiente desencadena el procesamiento. Se requiere la presencia de 12 cierres futuros consecutivos. Precio de A en t0, precio de B en t+2. Respectivamente se examinan cierres t+1 a t+10 y t+3 a t+10, ampliando a t+12 para B en el control de exposición.
- Movimiento firmado por dirección, en pips de 0,0001, menos un coste fijo por alternativa de 0,8 en EUR/USD, 1,2 en EUR/GBP y 1,3 en GBP/USD. Se considera favorable un par de cierres consecutivos estrictamente positivos después del coste. El resultado es una aproximación discreta a persistencia. No permite inferir un minuto continuo en verde, un precio bid/offer ejecutable o la secuencia dentro de la vela.

## Evidencia pareada

| Plazo | Ambos | Solo A | Solo B | Ninguno | A | B | B menos A en pp, IC semanal 95 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mismo fin t+10 | 2.140 | 957 | 572 | 2.909 | 3.097 (47,08 %) | 2.712 (41,23 %) | −5,85 [−7,17, −4,57] |
| Diez minutos cada una | 2.255 | 842 | 789 | 2.692 | 3.097 (47,08 %) | 3.044 (46,28 %) | −0,81 [−2,20, +0,56] |

De 6.792 disparos se pudieron evaluar 6.578. Quedaron fuera 15 ventanas próximas al cierre del viernes y 199 con otros huecos. El dato faltante permanece desconocido. En el caso extremo de que las 214 diferencias individuales fueran todas −1 o todas +1, las diferencias globales sobre 6.792 quedarían entre −8,82 y −2,52 pp a plazo común y entre −3,93 y +2,37 pp a igual duración. Estos límites de identificación son distintos de los intervalos por remuestreo.

| Serie | Completas / disparos | Diferencia a fin común | Diferencia con duración común |
|---|---:|---:|---:|
| 2025 limpia | 3.675 / 3.881 | −5,17 pp | −0,22 pp |
| 2026 parcial | 2.903 / 2.911 | −6,72 pp | −1,55 pp |
| EUR/USD | 2.439 / 2.511 | −6,52 pp | −1,76 pp |
| EUR/GBP | 1.233 / 1.301 | −3,89 pp | +1,30 pp |
| GBP/USD | 2.906 / 2.980 | −6,13 pp | −0,89 pp |

**Heterogeneidad.** El efecto con duración común en GBP/USD cambió de +1,33 pp en 2025 a −3,53 pp en 2026 y en EUR/GBP pasó de −0,77 a +4,89 pp. En EUR/USD se mantuvo cerca de −1,8 pp, con incertidumbre que abarca cero en ambos años. Los seis cortes son descriptivos. La selección original de reglas ya había usado estas series.

**Robustez.** Con un pip de coste común las diferencias fueron −5,73 pp y −0,70 pp. Con datos crudos de 2025, −5,00 y −0,08 pp. Los intervalos centrales se obtuvieron remuestreando 97 semanas con reemplazo, manteniendo los pares juntos y ponderando cada réplica por sus episodios, 10.000 réplicas, semilla 20261214. En 49 bloques de 14 días los intervalos fueron [−7,25, −4,53] y [−2,28, +0,62]. Retirar cada semana por turno dejó los efectos entre −6,00 y −5,67 pp y entre −0,97 y −0,60 pp. En 1.275 ventanas hubo otra señal completa a menos de doce minutos antes o a la misma hora, 127 del mismo par. Las observaciones distan de ser independientes y los intervalos son aproximados.

## Qué explica la diferencia

**Análisis posterior al contraste principal.** Si se conserva el precio de A pero se ignoran los primeros dos cierres, se llega al criterio en 2.901 casos. Del diferencial de 385 casos al minuto diez, 196 se pierden al recortar la observación (−2,98 pp). Otros 189 netos se pierden al cambiar el precio de referencia comparando exactamente los mismos cierres t+3 a t+10 (−2,87 pp, IC semanal [−4,13, −1,66]). En este último paso dejan de cumplir 761 y pasan a cumplir 572. La descomposición depende del orden elegido. No representa una entrada factible al precio antiguo. Extender luego el plazo de B añade 332 casos.

Al exigir además 180 minutos consecutivos previos, quedan 5.554 ventanas. El efecto a igual duración pasa a −1,71 pp [−3,16, −0,29]. Es una sensibilidad posterior y selecciona un régimen distinto de actividad y cobertura. No garantiza que el contexto M15 esté completo. La ausencia de una diferencia concluyente en la muestra principal no equivale a probar que el precio de entrada carezca de importancia.

**El movimiento de la media importa.** Se define la brecha firmada como dirección (compra +1, venta −1) multiplicada por EMA100 M5 menos precio. Su reducción se divide entre movimiento firmado del precio y desplazamiento opuesto de la EMA, ambos en pips. La EMA es la conocida por el motor antes de actualizar el cierre M5 correspondiente. En t+2, +0,028 de precio y +0,084 de media redujeron la brecha en +0,111 pips en promedio. En t+10, el precio aportó −0,072 y la media +0,434, para una reducción media de +0,362 pips. El avance del precio fue −0,151 en 2025 y +0,029 en 2026 al minuto diez. Estos promedios no representan frecuencia de toque. La variación de la brecha por sí sola no prueba una reversión ejecutable.

| Trayectoria agregada | A, 10 min | B, 8 min | B, 10 min |
|---|---:|---:|---:|
| Algún cierre neto positivo | 3.842 | 3.518 | 3.791 |
| Ningún cierre neto positivo en ventana | 2.736 | 3.060 | 2.787 |
| Mediana de minutos desde la referencia al primer cierre positivo, entre casos con alguno | 3 | 2 | 3 |
| Cierres positivos medios | 2,97 | 2,21 | 2,90 |
| Mediana del mejor avance neto por cierres, pips | 0,5 | 0,2 | 0,5 |
| Mediana de minutos hasta el máximo por cierres | 5 | 4 | 5 |
| Excursión adversa previa p90, pips, entre casos con algún positivo | 3,1 | 3,0 | 3,3 |

La excursión previa considera solo cierres netos anteriores al primer positivo y vale cero si fue positivo el primer cierre. El mejor avance usa todos los episodios completos y, en empate, el primer máximo.

## Fidelidad y reproducción

Se contrastaron los 6.792 disparos puros con 6.737 del exportador Python. Hubo 6.694 comunes por marca y lado, 6.579 con diferencia de resultado inferior a 0,05 pips, 43 exclusivos de Python y 98 exclusivos de TypeScript. Un contrato de TypeScript quedó abierto al final de la serie. No se filtró por coincidencia.

- En EUR/USD 2026, Python ocupa desde la barra 12:21 UTC del 12 de enero durante 27 barras y omite el cruce en la barra de liberación de las 12:48. El motor puro sí lo permite, con t0 a las 12:49. El siguiente disparo de Python es a las 12:52 en tiempo de barra.
- Al permitir la reentrada en la barra de liberación en el recuento diagnóstico de Python, la diferencia simétrica total de listas bajó de 141 a 50. Al usar también el primer índice donde transcurrieron 175 minutos de reloj como límite de ocupación, bajó a cero. Se conciliaron las listas de **entradas** de esta muestra. Las liquidaciones, tiempos y resultados individuales no quedan certificados como equivalentes. Se conservaron intactos los motores y las reglas primarias de simulación.
- El cálculo legado de Python avisó de división entre cero durante el calentamiento de EUR/GBP y GBP/USD en 2025. Se verificó que después de las primeras 4.501 barras no hubo ATR M5 igual a cero en ninguna lista usada. La exclusión de ventanas incompletas no descarta todas las secuelas de huecos en las EMA o en los extremos.

Desde la raíz del repositorio, con Python 3.14.6, NumPy 2.5.3, pandas 3.0.6, Node 24.18.0 y las dependencias locales de NestServer, ejecutar lo siguiente. Para EUR/USD 2026 se admite `LAB002_EURUSD` con la ubicación del archivo del manifiesto. Las huellas de entrada deben coincidir.

```bash
cd investigacion/estudios/LAB-002
python3 -B replica.py
python3 -B export_x4.py
python3 -B verificar.py
```

[replica.py](replica.py) ejecuta los cálculos locales de [export_fidelity.py](../../../docs/research/cascada-3tf/export_fidelity.py) y [x4.ts](x4.ts) con archivos intermedios temporales. [export_x4.py](export_x4.py) es opcional para transferir las referencias a LAB-003. Solo genera `investigacion/datos-privados/LAB-003/x4.csv` fuera de Git, sin reescribir un archivo de contenido diferente. [verificar.py](verificar.py) comprueba agregados y, si se generó la transferencia, vuelve a calcular incidencias con decimales directamente sobre los CSV. Esa segunda verificación coincidió en los seis pares-año.

Agregados reproducibles en [contrastes](contrastes.csv), [trayectorias](trayectorias.csv), [cobertura](cobertura.csv), [fidelidad](fidelidad.csv) y [controles posteriores](control.csv). En los controles `recorte` compara A recortada frente a A, y `precio` compara B frente a A recortada. La primera columna de resultados de cada contraste es la referencia.

**Dictamen.** La hipótesis de menor persistencia al esperar se sostiene bajo el plazo común. A igual duración la evidencia es sensible al subconjunto de datos y al par. No se justifica cambiar Cascada con esta comparación. Una nueva confirmación debe medirse contra una espera de la misma duración, contabilizando episodios perdidos y conservando el instante de disponibilidad real de cada variable.
