# LAB-009 · ¿Volvió el precio a la EMA100?

22 dic 2026 UTC · Exploración interna de Codex sobre Cascada v3 en `6908603` · [Siete recorridos privados](../../informes/EMA100-320.html) · [Plan](PLAN.md) · [Ampliación y orden de las pruebas](AMPLIACION.md) · [Índice](../../memoria/INDEX.md)

**Resultado.** Hay evidencia de que la distancia y la actividad habitual del par ayudan a estimar si el precio puede alcanzar la media en el tiempo disponible. La dirección del primer movimiento de ese tamaño sigue sin resolverse. En el histórico anterior de 2026, 323 de las 402 señales que cumplían ambos criterios tocaron la media. Solo 200 llegaron antes de que el precio alcanzara una referencia simétrica en contra. Otras 122 llegaron tras esa excursión adversa y una compartió vela con ella. El recuento de toques por sí solo ocultaría esa diferencia.

## Qué ocurrió en las no aprobadas

El trader intenta distinguir una pausa de un agotamiento verdadero. [Cascada](../../../NestServer/src/cascade/cascadeEngine.ts) se activa al cruzar la EMA100 M1, exige separación entre medias, estiramiento previo y espacio, y sigue la **EMA100 M5 móvil**. La EMA100 M15 de contexto y el objetivo teórico a mitad del camino miden cosas distintas. Un cierre por el broker interrumpe la observación del contrato. En esta investigación se sigue el mercado desde la alerta aunque el contrato haya acabado.

- De las siete, tres alcanzaron la EMA móvil y también su valor inicial en 175 minutos. Dos tuvieron dos cierres consecutivos del otro lado y alcanzaron también la EMA100 M15. Esas dos compartían un mismo extremo. La tercera tocó después de terminar el seguimiento de la posición y solo tuvo un cierre más allá de la media en el plazo.
- Las cuatro restantes ni siquiera alcanzaron la mitad del recorrido inicial. Tres tocaron la media entre 6 h 13 min y 8 h 50 min. Cuando ocurrió, en dos casos la media ya estaba del lado adverso respecto de la señal. En el tercero la media había cubierto el 92 % de la brecha. Para alcanzar los niveles originales necesitaron 12 h 32 min, 13 h 42 min y 18 h 49 min. La cuarta siguió sin toque hasta el cierre semanal, tras 4 h 18 min. Después se desconoce.
- En las 35 señales evaluables de EUR/GBP, 14 tocaron la media y seis el nivel inicial. En ocho solo se alcanzó la móvil. Hay dos fichas seleccionadas de este par. Las comparaciones por par son descriptivas.

## Qué puede medirse al disparar

**Distancia pendiente.** Dividir la diferencia absoluta entre cierre de señal y EMA100 M5 por el ATR14 M5 guardado. El estiramiento extremo en las últimas 60 velas que usa el motor describe el pasado. Este cociente dice cuánto falta ahora. Se eligió el corte de dos ATR porque la mitad del recorrido equivaldría a uno. Es un corte de investigación.

**Movimiento habitual a esa hora.** Para cada par y minuto UTC del disparo, buscar ese mismo minuto en cada uno de los 28 días civiles anteriores. Por cada ventana completa, medir desde el cierre de referencia la distancia al máximo y al mínimo de las siguientes 175 M1, sin valores negativos. Tomar la mediana de ambos sentidos agrupados. Se exigen diez días válidos como mínimo. Es una escala de actividad, sin usar la dirección futura. Las siete fichas tenían veinte días válidos.

**Combinación exploratoria.** El objetivo cabe en los dos ATR y en el movimiento habitual. Se formuló después de ver que así se separaban exactamente las siete fichas. Hay datos horarios suficientes en 194 de las 333 señales de tabla, entre el 24 nov y el 21 dic. Las 139 sin referencia quedan sin clasificar. Al excluir las siete, quedan 187 señales en 17 fechas UTC.

| Muestra | Hasta 2 ATR | Más de 2 ATR | Cumplen ambas | Falta alguna¹ | Diferencia de ambas, puntos e intervalo 95 % |
|---|---:|---:|---:|---:|---:|
| Simulación 2025 | 493/622 | 657/1.214 | 422/521 | 586/1.081 | +26,8 [+22,4, +31,2] |
| Simulación 2026 previa | 400/522 | 746/1.418 | 323/402 | 786/1.473 | +27,0 [+22,5, +31,5] |
| Seis pares, precio medio | 375/459 | 411/772 | 294/353 | 396/730 | +29,0 [+24,2, +34,4] |
| Alertas registradas | 99/126 | 93/207 | 57/68 | 54/126 | +41,0 [+23,4, +60,8] |
| Registradas sin las siete | 96/122 | 93/204 | 54/65 | 54/122 | +38,8 [+19,7, +59,0] |

¹ Se comparan solo casos con las dos medidas disponibles. Cada celda cuenta toques móviles a 175 min sobre alertas elegibles. No sumar muestras. El segundo histórico de 2026 comparte fechas con el primero. [Recuentos](resumen.csv) · [Intervalos](intervalos.csv).

**Coste del descarte.** Fuera de las siete, las 65 que cumplen incluyen 54 toques y 11 fallos. Las 122 que quedarían fuera incluyen 68 fallos y otros 54 toques. Se habría omitido la mitad de los retornos. Un control más sencillo que solo exige hasta dos ATR ya alcanza 99/126 frente a 93/207 en la tabla completa. En los 194 con historia horaria, solo seis cumplían el límite de dos ATR pero excedían la referencia horaria. Tres de esas seis llegaron. Hay poca información local sobre el beneficio de añadir esta segunda barrera a la primera.

## Qué lado alcanzó primero

En cada alerta se situó una segunda referencia al otro lado del precio a la misma distancia. Se comparó primero con ambos niveles fijos y luego actualizando las dos medias a partir de los mismos cierres M5. El control móvil empieza con una media hipotética. Sirve para aislar la geometría del objetivo. La siguiente tabla usa ambas condiciones y referencias móviles.

| Muestra | A favor primero | En contra primero | Misma M1 | Sin llegar a ninguna | Saldo en puntos e intervalo 95 % |
|---|---:|---:|---:|---:|---:|
| 2025 | 250 | 270 | 1 | 0 | −3,8 [−13,0, +5,4] |
| 2026 previa | 200 | 201 | 1 | 0 | −0,2 [−10,5, +9,7] |
| Seis pares, precio medio | 167 | 184 | 2 | 0 | −4,8 [−11,9, +2,4] |
| Registradas sin las siete | 32 | 30 | 3 | 0 | +3,1 [−30,0, +29,1] |

De los 54 toques de la última fila, 19 ocurrieron después de llegar en contra y tres fueron ambiguos. Con niveles fijos hubo 49 llegadas, 14 tras alcanzar primero el lado adverso. Los recuentos de primer lado coincidieron en esta fila. En toda la tabla, el control fijo arrojó 121 a favor, 126 en contra, cuatro empates y 82 sin llegar a ninguno. Estas pruebas no establecen que los dos sentidos sean equivalentes. [Detalle de simetría](simetria.csv).

**Holgura.** La excursión adversa se mide desde el cierre del disparo hasta antes de la primera vela de toque o hasta el final si no lo hubo. En las 65 el percentil 90 fue 5,31 ATR M5 frente a 5,16 en las 122 restantes. El grupo con más toques conserva excursiones adversas grandes. El [resumen](resumen.csv) también incluye la vela del toque como sensibilidad. No se atribuye ningún orden dentro de una M1.

## Madurez y momento de la observación

- **Al disparar.** En el histograma MACD de cierres M5 se usaron EMA de 12 y 26 periodos, señal EMA de nueve y ajuste recursivo. Se exigieron 100 velas M5 completas y las dos últimas consecutivas, estrictamente previas al cierre M1. Si el histograma subió para compra o bajó para venta hubo 122/220 toques. En el resto, 70/113. Diferencia de −6,5 puntos [−16,0, +2,7]. La mejora en la dirección esperada no se observa.
- **Quince minutos después.** 45 ya habían tocado. De las 288 pendientes, hubo 75/124 llegadas si el cierre había avanzado a favor y 72/164 si no. Entre quienes llegaron al menos a medio camino por mecha en esos quince minutos se observaron 42/52, frente a 105/236 en el resto. Al exigir cercanía de hasta dos ATR iniciales desde el último cierre a la media actualizada fueron 76/103 frente a 71/185. No se puede utilizar esta información a la hora original de alerta. Si se usara la mitad como descarte, se perderían 105 retornos posteriores.
- **Control a partir del minuto 15.** En esas 52, moviendo dos niveles equidistantes desde el nuevo precio durante los 160 minutos restantes, hubo 27 llegadas a favor primero, 21 en contra, dos empates y dos sin ninguna. En 2026 anterior las cifras fueron 142, 145, siete y nueve. Se desconoce el resultado de una estrategia de esperar para entrar.

**Predicción fuera del ajuste.** Se ajustó una logística L2 unitaria con intercepto libre y estandarización en 2025. El control tiene hora UTC en seno y coseno, logaritmo de ATR en pips, sentido y estiramiento. Se añade distancia normalizada y luego cada hipótesis por separado. En t+15 se incluye también distancia restante con el ATR original. Se evalúa el cambio en Brier, error cuadrático de la probabilidad, en las mismas filas para cada comparación. Un valor negativo mejora el error. Se vuelve a ajustar el control donde faltan variables. Los grupos comparados entre filas pueden variar.

| Variable añadida para predecir toque | 2026 anterior | Seis pares | Tabla, intervalo 95 % |
|---|---:|---:|---:|
| Distancia en ATR | −0,01008 | −0,01328 | −0,01569 [−0,03006, −0,00449] |
| Logaritmo de distancia / recorrido habitual | −0,00486 | −0,00535 | −0,01490 [−0,02687, +0,00153] |
| La misma razón controlando también distancia en pips | −0,00356 | −0,00289 | −0,01061 [−0,01873, +0,00023] |
| Histograma orientado | −0,00039 | −0,00048 | −0,00014 [−0,00129, +0,00094] |
| Alcanzó la mitad a 15 min | −0,00069 | −0,00188 | −0,00262 [−0,00754, +0,00304] |

La distancia también ayudó a anticipar el recorrido fijo opuesto en los tres conjuntos. La referencia por hora añade información histórica sobre el alcance, con más incertidumbre en la tabla. El efecto incremental del MACD en historia es pequeño y no concluyente en la tabla. [Todos los contrastes](brier.csv), incluidos los que no mejoran.

## Control de calidad y límites

- Cortes de [LAB-007](../LAB-007/corte.sql) y [estado del motor](corte.sql) en MySQL local. De 366 filas v3 hasta A400 quedan 365 señales únicas por par, hora y dirección. Una repetida con dos intentos fallidos. Del 12 nov 16:45 al 21 dic 22:54 UTC, seis pares. Se exige ancla a un pip o menos y 175 minutos consecutivos completos tras la alerta. Quedan fuera 26 viernes al final de sesión y seis discrepancias de EUR/USD. En la sensibilidad de 0,2 pips permanecen 310.
- De 333 señales, 192 llegaron por rango, 187 por cierre y 173 por dos cierres consecutivos a la media móvil. Solo 153 alcanzaron el nivel inicial. En 30 primeros toques móviles, la media había cubierto más de la mitad de la distancia. En cuatro, el nivel de toque ya no estaba a favor. En el subconjunto de 222 aperturas observadas, 129 toques y 103 llegadas al nivel fijo. El recorrido de precio parte del disparo y excluye costes y ejecución. Los resultados de verde real de demo siguen en [LAB-007](../LAB-007/RESULTADO.md).
- En las 333 se cotejó un [segundo cálculo](verificar.py) contra las velas originales. En 44 resultados del motor por EMA en plazo coincidió el minuto en los 44, con desviación máxima de 0,0653 pips al redondear hacia arriba en nivel. Coincidieron también los 97 vencimientos en plazo sin toque. De los 17 resultados por EMA o tiempo registrados fuera de 175 minutos, 11 difieren en minuto o presencia de toque frente a la reconstrucción en plazo. Hubo 171 cierres por broker, tres por objetivo y uno expirado. La duración guardada en `minutes_to_ema` también se usa para otras salidas. Se reconstruyó el recorrido sin tomar esa columna como etiqueta.
- La señal se conoce al cerrar M1. Se parte de EMA5 y EMA15 guardadas, se evalúa cada M1 y después se actualiza la media si corresponde, incluido el cierre coincidente del disparo. La primera vela evaluable es la siguiente al disparo. La reconstrucción larga acaba a las 24 horas, al primer hueco o al fin de serie. Un toque es un máximo que alcanza la media para compra o un mínimo que la alcanza para venta. El aporte de la media es el desplazamiento del nivel hacia el precio inicial dividido por la brecha inicial. Puede superar el 100 %. La secuencia dentro de una vela se desconoce.
- En los históricos de [LAB-002](../LAB-002/RESULTADO.md), EUR/GBP, EUR/USD y GBP/USD con cierre semanal excluido según Nueva York, se utilizó el motor TypeScript de referencia, 4.501 barras de calentamiento por serie, un contrato por par, salidas por EMA o tiempo, sin salida opcional por objetivo o stop. Se procesa M1 antes de incorporar cierres M5 y M15. Las seis series de precio medio anteriores a la tabla son la caché local de [LAB-008](../LAB-008/REPLICA.md), incluidos los tres pares JPY. Sus extremos son aproximaciones por promedio. [Fuentes](fuentes.csv) y [cobertura](cobertura.csv). La comprobación automática de minuto, motivo y nivel del motor pasó en las 1.836/2.614, 1.940/2.004 y 1.231/1.525 ventanas completas respectivas. La selección de 2025 es especialmente sensible a huecos.
- Asignar a los 32 casos de tabla excluidos todos los resultados posibles deja entre 73,9 y 79,9 % de toques para hasta dos ATR y entre 40,3 y 50,6 % para el resto. En 2025 los límites se solapan. En la tabla la comparación de ambas condiciones se mantiene sin EUR/GBP (84,6 frente a 45,0 %), con ancla de 0,2 pips (83,6 frente a 44,1 %) y conservando solo la primera señal por par, dirección y extremo durante tres horas (80,0 frente a 42,4 %).
- Intervalos percentiles de 10.000 remuestreos por semana UTC en las simulaciones y día UTC en tabla, preservando pares juntos, semilla 9009. Se repitió con bloques dobles. En las 187 alertas sin las fichas, la diferencia de toques pasa a un intervalo de +17,5 a +61,3 puntos con dos días. Los intervalos dependen de pocos bloques y omiten incertidumbre de ajuste, selección de criterio y comparaciones múltiples. No hay muestra ciega ni evaluación económica.

## Reproducción y decisión

Desde la raíz con Node 24.18.0 y Python 3.14.6, NumPy 2.5.3 y pandas 3.0.6. Requiere los cortes privados originales de LAB-007, LAB-008 y LAB-009, los históricos de LAB-002 y la caché referida. Se verifican los hashes antes de calcular. La salida privada de [corte.sql](corte.sql) se guarda como un único array JSON en `datos-privados/LAB-009/local.jsonl`. El visor individual se mantiene solo en el archivo local.

```sh
umask 077
J=investigacion/estudios/LAB-009
python3 -B "$J/historia.py"
python3 -B "$J/medir.py"
python3 -B "$J/contraste.py"
python3 -B "$J/verificar.py"
```

Huella SHA-256 del plan anterior a la reconstrucción `33114348096d1411c4b8e4e799a1a74cda4d62aeb6811c54c3609ed3d27658ad`. El documento de ampliación distingue las pruebas posteriores. Al repetir la ejecución desde las fuentes se reprodujeron idénticos los seis CSV agregados, las métricas individuales, el archivo de trayectorias y el visor. El mismo investigador hizo diseño, cálculo y revisión. No se tocó la reserva prospectiva.

**Decisión.** Conservar como variables de investigación la distancia en ATR, el recorrido habitual y la contribución de la media. Mantener el disparo. Para reabrir la hipótesis de agotamiento, medir en fechas nuevas el primer lado alcanzado a distancia igual, la holgura previa y los retornos sacrificados con cotizaciones del entorno que se usará. Definir antes la mejora mínima útil y el máximo de oportunidades a perder. La medición actual no valida un veto ni la rentabilidad en real.
