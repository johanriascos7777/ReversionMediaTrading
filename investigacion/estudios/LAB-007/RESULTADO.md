# LAB-007 · Qué ocurre cuando Cascada tarda en volver a verde

22 de diciembre de 2026 UTC · Exploración interna de Codex · [Índice](../../memoria/INDEX.md) · [Plan](PLAN.md) · [Ampliación](AMPLIACION.md) · [Visor privado con 36 recorridos](../../informes/Giros-tardios-320.html)

**Resultado.** En ocho de las quince fichas marcadas como peligrosas o no aprobadas, Capital siguió la operación hasta el plazo sin registrar verde. En la estimación central de mercado, cuatro de las ocho volvieron entre 3 y 12 horas y tres más entre 12 y 24 horas. Seis de esas siete marcaron antes un nuevo extremo en contra. En la octava se interrumpió la serie al cierre semanal.

La extensión adversa explica parte de la espera. El coste también importa. En dos de las ocho, quitar el ajuste de salida adelanta el retorno estimado a la primera hora. Conocer después que hubo otro extremo no permite reconocerlo al cruzar. El dato que mejor describe la espera a corto plazo en estos contrastes es cuánto falta para volver al verde al minuto diez. Su separación se debilita al llegar al plazo.

## Qué mide cada registro

- Se usó el [corte de MySQL](corte.sql) hasta A400 y la posición 320. En 366 alertas v3 hay 365 combinaciones de par, sentido y hora. La repetida corresponde a dos intentos fallidos. Hay 68 fallidas y 58 sin posición, 12 de estas con bloqueo consignado. Quedan 240 posiciones cerradas de Capital demo, 239 automáticas y una por Telegram. La inferencia se limita a aperturas observadas.
- Las señales de las 240 posiciones van del 12 nov 16:45 al 21 dic 22:54 UTC de 2026. Seis pares, 108 posiciones en noviembre y 132 en diciembre. Ninguna ventana de 175 minutos desde la apertura cruza el límite entre meses. Los recorridos largos se describen juntos. Los veredictos manuales solo delimitan ejemplos y exclusiones.
- Para Capital, el reloj de 10, 30 y 60 minutos empieza en el seguimiento, que coincide con la apertura registrada. La primera fase positiva confirma verde observado. Si no apareció, se exige una lectura hasta el horizonte y ausencia de huecos registrados en la primera fase. Una interrupción o un cierre antes de tiempo deja el caso indeterminado, salvo que ya conste verde. En 24 posiciones hubo algún hueco en el seguimiento. La ausencia de huecos registrados tampoco garantiza cada tick.
- El contrato marca **175 minutos desde la señal**, cinco menos que tres horas. Para declararlo agotado sin verde se exigió observación hasta ese punto sin huecos. En [contrastes.csv](contrastes.csv), esa variable es `plazo`. Exigir 175 minutos enteros desde el inicio del seguimiento (`late175`) deja 6 casos sin verde de 214 clasificables. Varias últimas lecturas quedan a segundos de esa segunda frontera.
- En 208 de las 240 hubo fase verde. Entre esas 208, la mediana de espera fue 240,5 s, el peor registro previo mediano fue −4,36 USD y la mediana del instante del mejor verde fue 1.141 s desde apertura. Los USD describen las lecturas de demo y dependen del tamaño. En 156 de las 240 se observaron al menos 60 s desde el inicio de una fase verde a su última lectura sin hueco. La duración acumulada por fases puede incluir segundos hasta la siguiente transición. Un tramo de 60 s es una referencia exploratoria.
- Las 15 fichas seleccionadas suman 7 no aprobadas y 8 peligrosas. Cuatro tuvieron verde, dos de ellas tras casi una hora o más. Tres terminaron antes de 21 minutos de seguimiento. Las ocho restantes agotaron el plazo sin fase verde. Los detalles, los otros nueve casos de plazo agotado y las quince coberturas insuficientes están en el visor local.

| Horizonte en Capital | Verde observado | Sin verde con cobertura | Indeterminadas | Límites de la fracción sin verde sobre 240 |
|---|---:|---:|---:|---:|
| 10 min desde apertura | 153 | 75 | 12 | 31,3–36,3 % |
| 30 min desde apertura | 181 | 46 | 13 | 19,2–24,6 % |
| 175 min desde señal | 208 | 17 | 15 | 7,1–13,3 % |

De las 32 sin fase positiva, 15 tienen cobertura insuficiente hasta el plazo. En cinco de esas quince consta un cierre por objetivo con beneficio. El registro de fases puede perder un instante favorable. El precio de cierre y una fase sostenida responden a preguntas distintas.

## Qué se vio después del cierre

La trayectoria de Twelve Data se calcula con cierres de un minuto, desplazando la hora de inicio de cada vela al cierre. Se usa la entrada registrada de Capital. Para compra se resta la entrada al cierre histórico y para venta se invierte el signo. Al resultado se le resta medio spread inicial como hipótesis de salida. Se toma la hora del **segundo de dos cierres consecutivos estrictamente favorables** posteriores a la apertura. Los minutos de mercado se cuentan desde la señal. Se detiene la serie al primer hueco o cierre semanal y se conserva un retorno visto antes de la interrupción.

Las velas de otra fuente no reconstruyen bid y ask de Capital ni el primer tick positivo. El spread futuro puede variar. La holgura estimada usa el peor cierre ajustado hasta el segundo favorable o el fin de la serie y puede omitir extremos intraminuto. El máximo para ventas o mínimo para compras ya venía fijado en la alerta con hasta 181 velas de un minuto, incluida la de disparo. Para contarlo como rebasado se exige un cierre más allá del nivel.

**Entre las 17 que llegaron al plazo sin verde en Capital** se obtuvo lo siguiente con medio spread. [Recuentos por coste, grupo y cobertura](retornos.csv).

| Primer par de cierres favorables | Marcadas | Otras | Total |
|---|---:|---:|---:|
| Hasta el minuto 175, discrepancia entre fuentes | 0 | 2 | 2 |
| Entre 176 y 180 | 0 | 1 | 1 |
| Pasadas 3 h y hasta 12 h | 4 | 3 | 7 |
| Pasadas 12 h y hasta 24 h | 3 | 0 | 3 |
| 24 h completas sin retorno | 0 | 1 | 1 |
| Cierre semanal previo, sin retorno observado | 1 | 2 | 3 |

Los diez retornos pasadas tres horas ocurrieron también después del cierre registrado. Ocho rebasaron antes el extremo adverso. La mediana de la mayor desviación en contra entre esos diez fue 18,83 pips, equivalente a una mediana de 7,36 ATR de 5 min al normalizar cada caso. Los diez son una selección de recuperaciones. La posición con 24 horas completas sin retorno llegó a 160,47 pips en contra en esa estimación.

**Sensibilidad.** En las ocho marcadas, con ajuste cero, medio y un spread adicional, respectivamente, aparecieron 5, 7 y 7 primeros retornos pasadas tres horas hasta 24 h. Entre las 17 fueron 6, 10 y 12. Un coste mayor puede retrasar el primer par o eliminarlo. Las 12 h estaban previstas en el plan. Las 24 h, la ruptura del extremo y los controles de dirección son exploraciones posteriores.

**Control más amplio.** Se excluyen del análisis de mercado seis anclas de EUR/USD con más de un pip de diferencia entre la señal y el cierre histórico. De las 234 restantes, 222 tenían continuidad hasta 175 min y 31 carecían de dos cierres favorables ajustados hasta entonces. De esas 31, a las 12 h habían vuelto 16, de las cuales 13 rompieron antes el extremo. Quedaron 9 sin retorno con 12 h completas y 6 incompletas. A 24 h habían vuelto 22, de las cuales 19 rompieron el extremo. Quedaron 1 completa y 8 incompletas sin retorno. Con tolerancia de 0,2 pips quedaron 205 recorridos, 30 sin retorno a 175, 16 retornos posteriores hasta 12 h y 21 hasta 24 h.

Para controlar cuánto aporta simplemente observar durante más tiempo, se tomó **el mismo precio de señal para ambos sentidos** y se descontó un spread inicial a cada uno. Entre los mismos 178 recorridos completos de 12 h, al minuto 175 hubo 148 favorables en el sentido de la señal, 153 en el opuesto y 123 en ambos. A las 12 h fueron 168, 166 y 156. El regreso tardío por sí solo dice poco sobre el acierto de dirección.

## Qué se podía saber a tiempo

| Dato disponible | Sin verde al minuto 30, condición presente | Ausente | Comprobación |
|---|---:|---:|---|
| En la señal, superar los 15 cierres previos a favor | 31/151 | 14/70 | Con tolerancia de 0,2 pips, 29/137 y 14/67. |
| En la apertura, spread de al menos 0,5 ATR5 | 15/35 | 31/192 | Al quitar las 15 fichas, 11/31 y 25/184. |
| Sin verde a 10 min, retroceso del precio medio de al menos 1 ATR5 desde la primera muestra | 12/14 | 34/59 | Al plazo, 5/14 y 12/56. |
| Sin verde a 10 min, distancia de salida a la entrada de al menos 1 ATR5 en contra | 26/33 | 20/40 | Al quitar las 15 fichas, 18/25 y 18/38. |

ATR5 es el ATR de velas de cinco minutos guardado en la señal. Los cortes los propuso Codex para investigar. El retroceso se mide de la primera muestra del primer minuto a la última disponible entre los minutos nueve y diez, con separaciones de hasta 90 s. La distancia de salida usa esa última muestra, bid en posiciones de compra y oferta en posiciones de venta, en relación con la entrada. El coste ya está incluido. Esta comparación simple y la combinación de spread alto o retroceso se añadieron después de ver los primeros datos. La combinación dio los mismos recuentos a 30 min que la distancia.

- **Precio frente a la media.** Se invirtió la EMA100 de un minuto desde su valor registrado hasta el cierre más adverso de los últimos 60. El menor avance del precio en las 232 brechas positivas fue 51,9 % de la brecha inicial. El grupo propuesto de menos de la mitad quedó vacío. El criterio no discrimina en esta muestra.
- **Coste inicial.** El spread alto dejó 15–22 casos sin verde a 30 min de 42 al variar el supuesto sobre faltantes. En el otro grupo fueron 31–37 de 198. En noviembre se observaron 4/15 frente a 13/84 y en diciembre 11/20 frente a 18/108. Al retirar EUR/GBP quedaron 6/20 y 31/191. Con el modelo paralelo de un pip, 8/40 y 21/193. El par y la sesión pueden confundir el contraste. Hubo tramos verdes de al menos 60 s en 20 de las 42 de coste alto.
- **Holgura a diez minutos.** De 75 sin verde con cobertura, 34 estaban al menos a un ATR5 en contra. A 30 min hubo un caso desconocido por grupo, con límites de 26–27/34 y 20–21/41. Al plazo fueron 9/32 frente a 8/38. Al quitar las fichas seleccionadas, el orden al plazo se invirtió a 3/24 y 6/36. En 17 de las 34 más distantes hubo después un tramo verde de 60 s. Una posición a 1,92 ATR5 en contra llegó a verde a los 11 min 43 s de seguimiento.
- **Ruptura observada a tiempo.** Entre las que aún carecían de retorno de mercado a 30 min, 9/14 que ya habían roto el extremo siguieron sin retorno a 175, frente a 22/52 de las demás. En noviembre fueron 7/8 y 7/23. En diciembre se invirtió a 2/6 y 15/29. A los diez minutos solo tres de 118 habían roto. El resultado retrospectivo de seis rupturas antes de siete retornos en las marcadas no se sostiene como filtro temprano.

## Qué aporta la trayectoria frente a la distancia

La [ampliación](AMPLIACION.md) se fijó después del primer análisis, antes del emparejamiento. De las 75 posiciones sin verde a diez minutos se pudieron comparar las cotizaciones de los minutos 5 y 10 en 74. Dos de las 74 carecían de desenlace conocido a 30 min.

- Sin igualar la distancia a los diez minutos, seguían sin verde a los 30 min 10/25 de las que se acercaban y 35/47 de las demás. Al emparejar dentro de cada mes a una distancia de hasta 0,20 ATR5 entre casos, quedaron 18 parejas. Siguieron sin verde 10/18 y 12/18. De las ocho discordantes, tres tuvieron demora solo cuando se acercaban y cinco solo en la otra. La diferencia se invirtió entre noviembre (4/7 y 3/7) y diciembre (6/11 y 9/11). Con margen 0,10, el total fue 8/14 y 9/14.
- Al plazo, 3/17 y 7/17 seguían sin verde en las parejas comparables. A margen 0,10 fueron 3/13 y 5/13. Los tramos verdes de 60 s fueron 11/20 y 9/20 con margen 0,20, y 7/15 y 8/15 con 0,10. Se empareja de nuevo para cada horizonte con desenlace conocido. La muestra es pequeña y no está igualada por sesión ni par.
- En 45 aperturas se encontró otra simultánea o hasta quince minutos antes con exposición en el mismo sentido a una divisa en otro par. Siguieron sin verde al minuto 30 en 9/42 frente a 37/185 y al plazo en 2/40 frente a 15/185. Entre 40 parejas con desenlace de plazo conocido, solo en una se agotó sin verde en ambas. Las coincidencias pueden concentrar un mismo movimiento. Faltan pruebas de que anticipen por sí solas la espera.

[Resultados del emparejamiento y exposición compartida](trayecto.csv). Los casos con las 15 fichas retiradas se excluyen como posiciones evaluadas, conservando el historial de aperturas que efectivamente las precedió.

## Precisión y dictamen

Intervalos descriptivos del 95 % para la diferencia en puntos porcentuales de la fracción sin verde, grupo con condición menos grupo sin condición. Remuestreo de bloques de fechas de señal en UTC, semilla 7007 y 10.000 réplicas, descartando las que perdieron un grupo. Los bloques de dos días son consecutivos, fijos y comienzan el día de la primera señal. Se usan los bloques con datos, 20 diarios o 13 dobles para coste y 17 o 11 para el minuto diez. Los bloques no separan todos los movimientos de divisa y los intervalos no corrigen la exploración de múltiples variantes.

| Condición | Diferencia a 30 min y rango diario | Rango con dos días | Diferencia al plazo y rango diario |
|---|---:|---:|---:|
| Spread ≥ 0,5 ATR5 | +26,71 [3,96 a 49,35] | −0,41 a 54,29 | +10,85 [−0,75 a 24,22] |
| Retroceso del precio medio ≥ 1 ATR5 | +28,09 [14,94 a 46,32] | 17,61 a 44,30 | +14,29 [−22,00 a 38,06] |
| Distancia de salida ≥ 1 ATR5 | +28,79 [16,67 a 44,37] | 18,77 a 42,27 | +7,07 [−9,13 a 25,04] |

**Dictamen exploratorio.** La holgura desfavorable a los diez minutos ayuda a describir cuánto se alarga la espera a treinta minutos en esta muestra. Queda inconclusa la capacidad de reconocer de antemano quién agotará el plazo. Un recorrido que pasa a favor horas después pudo exigir una extensión grande. La separación por coste depende en parte del par. No se puede inferir de aquí que el retraso de ejecución sea inocuo para cada caso. No se compararon políticas de entrada, salida o ampliación del plazo.

**Siguiente comprobación propuesta.** En semanas nuevas, separar para cada alerta el coste al abrir, el desplazamiento del precio medio a diez minutos y la distancia a la entrada usando el lado de salida. Comparar el pronóstico con usar únicamente esa distancia. Medir el primer verde a treinta minutos y al plazo, la extensión posterior a diez minutos y los tramos de 60 s que se perderían. Congelar duración y utilidad mínima antes de mirar los desenlaces. Mantener seguimiento de mercado separado, con sus propias etiquetas de cobertura. Una mejora que desaparezca a igual distancia o se limite a un solo par no justificaría un filtro general. No se cambió el motor ni se ejecutó la réplica de [LAB-006](../LAB-006/PLAN.md). Las fechas vistas hasta A400 quedan como exploración.

## Reproducción y revisión

Revisión base `6908603f9fcb6542a5a75dfb6cb56abfbaadd8f4`. Entorno local Python 3.14, pandas 3.0.6, NumPy 2.5.3 y Node 24.18.0. Las tres consultas de [corte.sql](corte.sql) se leyeron en una sola transacción MySQL de solo lectura con instantánea consistente y fechas como texto. Cada resultado ocupa una línea JSON en el archivo privado. Se usaron los históricos M1 de LAB-003, ext297 y 14 ventanas complementarias de Twelve Data. Se excluyó desde el viernes a las 17 h de Nueva York hasta el domingo a esa hora. Las series terminan el 18 dic a las 22:00 UTC, salvo GBP/JPY, con última vela al 22 dic a las 04:15 UTC.

Desde la raíz con los insumos privados disponibles, comprobar las huellas antes de recalcular.

```sh
estudio=investigacion/estudios/LAB-007
privado=investigacion/datos-privados/LAB-007
shasum -a 256 -c "$privado/fuentes.sha256"
python3 -B "$estudio/medir.py" --horas 12
python3 -B "$estudio/medir.py" --horas 24
python3 -B "$estudio/contrastes.py"
python3 -B "$estudio/trayecto.py"
python3 -B "$privado/visor.py"
```

| Objeto | SHA-256 |
|---|---|
| Plan inicial | `18c4baef55de3708785c5ba23f2928694a676e8a1671cea473715f387e7299e9` |
| Ampliación | `234daee621963569a781014c444536912acffd395aa4c9b84c165d0de4429c92` |
| Corte de MySQL | `4d75e18e6d7561c359059f8e24c88fc96f961d15874c9ea7ca470de003814bb0` |
| Manifiesto de 77 insumos privados | `ea993c63fd259ed362996013fd8821259629d304e78658d3a5035851755a97d3` |

Revisión interna por el mismo autor. Se contrastaron los recuentos principales de coste y distancia por SQL y la distancia por aritmética decimal en la ampliación. El generador del visor recalculó los 36 recorridos con decimales, comprobando retorno a cada coste, ruptura y peor desviación. Se probaron los tres horizontes y los tres costes en escritorio y móvil. El corte, los históricos, las medidas individuales y el visor son privados y se excluyen de Git.

**Bitácora del 22 de diciembre UTC.** En el cálculo inicial se corrigieron las unidades de tiempo y se permitió que el modelo alternativo de un pip comience en verde. La referencia de Capital comienza en rojo en las 240. En la comprobación decimal ampliada se limitó a cero la excursión en contra cuando todos los cierres ajustados eran positivos, como en el cálculo principal. Las cifras publicadas usan la versión corregida. No hubo reserva ciega ni revisión externa.
