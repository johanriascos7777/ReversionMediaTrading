# LAB-008 · El coste de un rebote en Capital.com

22 dic 2026 UTC · Investigación interna de Codex sobre [LAB-007](../LAB-007/RESULTADO.md) · [Visor privado](../../informes/Capital-y-giros-320.html) · [Plan](PLAN.md) · [Horarios y huecos](AMPLIACION.md) · [Réplica anterior](REPLICA.md) · [Índice](../../memoria/INDEX.md)

**Conclusión.** El coste relativo distingue cuánto movimiento queda aprovechable en los siguientes treinta minutos. Un spread grande frente al ATR también perjudica al sentido opuesto. No demuestra que el giro esté equivocado. La forma de los últimos extremos y el tamaño del cruce de la EMA100 M1 no aportaron una señal estable de agotamiento. Ninguna de las quince fichas elegidas cruzó un corte con financiación registrada.

## Dos costes distintos

**Spread.** Capital agrega precios de divisas y cotiza dos lados con una diferencia variable según el mercado. La compra entra al ask y se valora al bid. La venta entra al bid y se valora al ask. Frente al precio medio y suponiendo ejecución a la cotización, el coste de ida y vuelta equivale a la mitad del spread al abrir más la mitad al salir. La diferencia entre la entrada real y el lado de salida ya incorpora el coste. Restarlo otra vez lo duplicaría. [Formación de precios](https://help.capital.com/hc/es/articles/25624216879378-C%C3%B3mo-se-fijan-los-precios-de-nuestros-mercados) y [tarifas de Capital.com](https://capital.com/es-int/ways-to-trade/fees-and-charges).

**Financiación.** Para un CFD de divisas sujeto al ajuste importa si sigue abierto al corte del instrumento. En la tarifa por sentido intervienen el TomNext, que refleja el paso de la liquidación de un día al siguiente, y la tarifa del proveedor. La tasa se aplica al valor total expuesto, con posible conversión a la moneda de la cuenta. Puede generar un cargo o abono. La tarifa de un instrumento puede cambiar de un día a otro. Consultar en el ticket el importe previsto, el sentido y el siguiente corte. La documentación contempla exenciones para 1X y muchos CFD sin apalancamiento. [Ejemplo oficial de forex](https://capital.com/es-int/ways-to-trade/pricing), [modelo de precios](https://capital.com/es-int/about-us/how-capital-makes-money) y [guía de financiación](https://help.capital.com/hc/es/articles/360016641939--Qu%C3%A9-es-la-tarifa-de-financiaci%C3%B3n-nocturna).

**Calendario observado.** La [API](https://open-api.capital.com/) de la demo mostraba en los seis pares el siguiente corte el 22 dic de 2026 a las 22:00 UTC, 17:00 de Bogotá. Los 36 asientos se registraron durante los tres primeros minutos después de esa hora en el periodo estudiado. Utilizar el próximo `swapChargeTimestamp` del instrumento, evitando fijar el horario para todo el año. El visor conserva las tasas de la consulta separadas de los asientos históricos.

**Discrepancia abierta.** La [guía internacional](https://help.capitalccbah.com/hc/en-us/articles/9639757326738-What-is-the-overnight-funding-fee) describe desde el 11 de mayo de 2026 ajuste de tres días el miércoles para la mayoría de pares, con excepciones, y ninguno el fin de semana. La demo registró diez SWAP en sábados y domingos UTC y Bogotá, por un neto de −8,96 USD. En cinco posiciones que cruzaron el fin de semana constan tres asientos por posición. No es posible inferir de aquí la causa, si hubo exceso de cobro ni el calendario efectivo de una cuenta real. [Limitaciones de la demo](https://help.capital.com/hc/en-us/articles/27683070639122-Do-demo-accounts-use-real-funds).

## Qué pagó la demo

Se usó exclusivamente el entorno demo configurado, seleccionando la subcuenta en sesiones de consulta temporales. Tras autenticar, se leyeron instrumentos, actividad, transacciones e históricos del 12 nov al 21 dic, sin tocar órdenes, ajustes ni saldos. Los horarios y tasas siguientes se consultaron el 22 dic a las 04:44 UTC. Se descartaron identificadores externos y credenciales en los archivos de resultados. Las cifras de posiciones solo están en el informe privado.

| Conciliación | Resultado |
|---|---|
| Cierres verificados por ID | 240 de 240. Los 235 importes disponibles en MySQL coinciden con TRADE. En cinco faltaba el importe local. |
| Cortes nocturnos | 36 asientos en 26 posiciones. 30 cargos por 47,24 USD y 6 abonos por 4,27 USD. Saldo de −42,97 USD. |
| Primer verde entre las 26 | En 18 precedió al corte, en 2 llegó después y en 6 faltó una fase verde registrada. |
| TRADE más SWAP | Dos cierres positivos pasan a saldo negativo. Ambos habían tenido verde antes del corte. |

Los SWAP no incluyeron ID de posición. Se cruzaron instrumento y hora del corte con intervalos de actividad del broker, incluyendo la comprobación de operaciones ajenas a la cohorte. En cada corte había una sola candidata de ese par. No quedaron cortes abiertos sin asiento. Es una atribución por coincidencia única. El [adaptador](../../../NestServer/src/execution/capital/capital.adapter.ts) extrae TRADE para el resultado de cierre. Los asientos SWAP van aparte. En seis operaciones el cierre de MySQL difirió del de actividad en más de 60 s. Se usó actividad para atribuir ajustes. El cierre en actividad y la transacción distaron como máximo 0,19 s. [Importes agregados](financiacion.csv).

## Qué cambia al usar el spread observado

El [seguimiento](../../../NestServer/src/execution/tracking/execution-tracker.service.ts) guarda como spread inicial la primera observación, una mediana de 2,1 s después de la apertura de Capital. Las 240 coincidieron con la primera muestra y el signo de las 24.794 muestras coincidió con el que dan la entrada y el lado de salida. Las muestras por minuto omitieron 26 de las 208 posiciones con verde en fases. Se usan las fases de alta frecuencia para el primer verde observado y los tramos. No se premia el neto final de demo.

| Par | Posiciones | Mediana inicial, pips | Mediana de spread / ATR5 | Sin fase verde | Con verde solo al simular 1 pip |
|---|---:|---:|---:|---:|---:|
| EUR/USD | 47 | 0,7 | 0,23 | 2 | 0 |
| USD/JPY | 28 | 1,2 | 0,24 | 1 | 1 |
| GBP/USD | 52 | 1,3 | 0,35 | 7 | 2 |
| EUR/JPY | 42 | 2,0 | 0,36 | 8 | 6 |
| GBP/JPY | 53 | 2,4 | 0,35 | 8 | 3 |
| EUR/GBP | 18 | 2,0 | 0,74 | 6 | 5 |

El [modelo paralelo de un pip](../../../NestServer/src/execution/tracking/pnl.ts) ajusta el resultado de Capital por la diferencia entre el coste de ambos lados y un pip. Es contrafactual. En dos posiciones EUR/USD encarece la entrada lo suficiente para eliminar un verde. En 17 de 32 sin fase verde aparece alguna lectura positiva y en seis de esas 17 hay un tramo de al menos 60 s. De las 17 sin verde **con seguimiento hasta el plazo**, diez tendrían alguna lectura positiva y cuatro un tramo de 60 s. El menor coste no está garantizado. [Spreads](spreads.csv) y [fases](fases.csv).

**En la alerta.** El spread de la vela de Capital al cierre que dispara, dividido por el ATR14 de velas de cinco minutos guardado en Cascada, fue al menos 0,50 en 44 posiciones. El primer spread del seguimiento cruzó ese umbral en 42 de ellas. Las otras 196 quedaron por debajo en ambas lecturas. Es una referencia reconstruida de mercado, sin garantizar disponibilidad de la cotización en el instante de recepción.

- Entre las 44, hubo 32 verdes, incluidos 22 con un tramo de al menos un minuto. A treinta minutos desde el seguimiento, 15 de 37 clasificables seguían sin verde. Con los siete desenlaces inciertos los límites son 15–22 de 44. En el otro grupo fueron 31 de 190, con límites 31–37 de 196. Al plazo de 175 minutos desde la señal fueron 6/38 y 11/187.
- Solo seis de las 240 tenían spread de señal igual o superior al recorrido teórico de medio camino hacia la EMA100 M5 inicial. Cuatro registraron verde, tres por al menos un minuto. El recorrido del motor es una distancia en su propia fuente. El nivel de Capital puede diferir de Twelve Data. Comparar tamaños no garantiza que un objetivo se ejecute.
- En la primera hora desde las 22:00 UTC solo se abrieron cinco de las señales registradas. En las cinco el coste fue alto. Los demás horarios también contienen spreads altos. El tamaño de la muestra impide prohibir una hora completa.

## Qué ocurrió después de las tres horas

Se actualizaron los 36 recorridos del visor de LAB-007 con entradas y aperturas del broker y cierres históricos de Capital. Se exige un par de cierres consecutivos favorables del lado de salida después de la apertura. Los minutos corren desde la señal. Este ejercicio incluye precio y spread, excluye financiación posterior hipotética y no sustituye una fase de Capital. [Comparación con la aproximación anterior](recorridos.csv).

Entre las 17 sin verde al plazo, LAB-007 estimó dos regresos dentro de los 175 min y otro antes del minuto 181. Ninguno de esos tres se confirmó con dos cierres de Capital. Al detener la serie al primer hueco, solo cuatro de las 17 mostraron retorno documentado, todos después de tres horas. Al permitir tramos separados sin combinar velas a través de huecos, nueve más mostraron un par favorable después de la pausa diaria. Quedaron cuatro sin retorno observado. Se interrumpieron por fin de semana o falta de datos. En las ocho fichas elegidas con plazo agotado son cuatro continuas, tres tras la pausa y una truncada por el viernes. Las tres que cruzaron una pausa habrían atravesado un corte adicional con importe desconocido.

La primera ventana usa los mismos 175 minutos, 12 y 24 horas de LAB-007, con fin del histórico a las 04:15 UTC del 22 dic. La actividad mostró que en siete posiciones el minuto de apertura difería del registrado en la aplicación. Usar el reloj del broker no cambió el primer par observado. Los gráficos postcierre son una simulación, sin información de cada tick ni una salida ejecutable garantizada.

## Qué distingue al rebote

Se tomó como favorable una trayectoria con dos cierres M1 consecutivos positivos dentro de 30 min, antes de que el precio medio cerrase un ATR5 en contra de su punto de partida. La compra parte del ask y la venta del bid de la vela de señal. Se repitió desde el mismo instante en el sentido opuesto y entre puntos medios sin spread. Solo se considera el precio a cada cierre, sin afirmar qué sucedió dentro de la vela ni que se pudiera entrar exactamente allí.

**Cobertura.** 366 alertas de LAB-007 hasta A400, 365 únicas al descontar una repetición fallida. Hay 359 con precio de Capital en la alerta, 336 con 30 minutos completos y 330 al exigir también las diez velas previas y diferencia máxima de un pip entre Twelve Data y el precio guardado. Seis señales surgen durante la pausa sin ancla de Capital. La diferencia absoluta mediana entre el medio de Capital y el precio guardado fue 0,919 pips en las 359 disponibles. Las 330 incluyen 223 aperturas y 107 señales sin posición cerrada. A 175 min quedan 271 con cobertura. En 915 muestras del broker próximas al minuto el error mediano de bid y ask respecto al cierre histórico fue cero pips. Mover el reloj un minuto elevó los errores medianos a 0,5–0,6 pips.

| Muestra | Spread menor de 0,50 ATR5 | Spread de 0,50 ATR5 o más | Diferencia en puntos e intervalo diario del 95 % |
|---|---:|---:|---:|
| Señales registradas | 165/266 · 62,0 % | 22/64 · 34,4 % | −27,66 [−45,08 a −3,96] |
| Simulación histórica anterior | 663/1.054 · 62,9 % | 145/367 · 39,5 % | −23,39 [−28,92 a −17,70] |

- Al retirar las quince fichas, quedaron 163/258 y 19/57. Al retirar EUR/GBP, 163/264 y 17/37. Con anclas de las dos fuentes a un pip entre sí, 91/138 y 13/43. Con 0,2 pips entre Twelve Data y el motor, 155/245 y 21/62. Los intervalos con dos días fueron [−45,79 a −5,22] para el registro y [−28,82 a −18,09] para la simulación.
- En las 64 de coste alto, 55 cumplieron el criterio de punto medio, pero solo 22 al incluir bid y ask. En 33 el movimiento no alcanzó a cubrir el coste a tiempo. El sentido opuesto también perdió frecuencia con el coste alto, 16/64 frente a 164/266. La diferencia entre sentidos en los dos grupos no fue concluyente. A 175 minutos, al permitir el regreso aun tras una extensión, volvieron 34/46 y 188/225.
- **Extremos.** Se comparó el mínimo de las últimas cinco velas M1 con las cinco anteriores en compras y el máximo en ventas. A favor de la hipótesis se exigía un mínimo más alto o un máximo más bajo. El resultado conjunto fue 113/195 frente a 74/135, diferencia +3,13 puntos [−7,47 a +11,83]. En noviembre fue 58/103 frente a 36/75 y en diciembre 55/92 frente a 38/60. También se invirtió entre los dos periodos del histórico anterior. En los 195 casos de forma favorable, el control contrario obtuvo exactamente 113 éxitos.
- **Margen de cruce.** Superar la EMA100 M1 en más de medio spread se probó después del primer contraste, según [la ampliación histórica](REPLICA.md). Cumplieron el desenlace 69/124 frente a 118/206 en el registro y 327/541 frente a 481/880 en simulación. En el registro, la distancia a la EMA procede del motor y el coste de Capital. En el histórico ambas son de Capital. No se confirmó una ventaja incremental.

[Grupos y coberturas](grupos.csv) · [Intervalos](intervalos.csv) · [Réplica por periodo](replica.csv) · [Incertidumbre de la réplica](replica_intervalos.csv).

### Prueba temporal y límites

Ajuste logístico con intercepto sin penalizar y penalización L2 unitaria. Se tipifican con el tramo inicial el par, sentido, seno y coseno de la hora UTC, logaritmo de ATR5 en pips, espacio relativo a EMA5 y estiramiento. Se añade el spread relativo y luego, por separado, la forma o el margen del cruce. El Brier es el error cuadrático medio de las probabilidades, donde menos es mejor. Se excluyen del ajuste las ventanas que alcancen el siguiente periodo.

| Ajuste y evaluación UTC | Contexto | Con spread | Con spread y extremos | Con spread y margen |
|---|---:|---:|---:|---:|
| Julio–septiembre a octubre–11 noviembre, 789 y 632 | 0,23986 | 0,23467 | 0,24096 | 0,23517 |
| Noviembre a diciembre registrados, 178 y 152 | 0,26439 | 0,26297 | 0,27215 | 0,26685 |

Frente al contexto, el cambio en Brier con spread fue −0,00519 [−0,00872 a −0,00174] en la simulación y −0,00142 [−0,01044 a +0,00813] en el registro. Las diferencias simples de proporciones incluyen composición por par y horario. No se ha demostrado una mejora predictiva independiente en la tabla. [Sensibilidades](pronostico.csv) y [comparativa](replica_pronostico.csv).

Los intervalos percentiles remuestrean fechas de señal UTC en bloques de uno y de dos días, 10.000 réplicas y semilla 8008. Hay 23 bloques diarios en la tabla y 85 en la réplica para los contrastes completos. Para el Brier de evaluación hay 13 y 36. Las probabilidades se dejan fijas y solo se remuestrean los errores. No se ajusta por multiplicidad. Los periodos ya han sido examinados y no sustituyen la reserva de LAB-006.

**Dictamen y próximo paso.** Conservar como referencia descriptiva el cociente spread / ATR5 y el coste frente al recorrido inicial. Mostrar aparte si el plazo previsto atraviesa el próximo corte y el ajuste estimado en la cuenta. Para investigar madurez, separar los episodios en los que hubo giro de precio medio insuficiente para cubrir costes de aquellos sin giro incluso en el medio. Comprobar cualquier nueva medida frente al lado opuesto, con cobertura, verde duradero y peor holgura en semanas nuevas. Las pruebas actuales no justifican bloquear entradas, cambiar el motor ni ampliar el plazo.

## Reproducción y comprobación

Git base `6908603f9fcb6542a5a75dfb6cb56abfbaadd8f4`. Python 3.14.6, pandas 3.0.6, NumPy 2.5.3, Node 24.18.0. [Extracción MySQL](corte.sql) con las dos listas en líneas JSON, sesión local consistente de solo lectura. La [API de Capital](https://open-api.capital.com/) proporcionó actividad aceptada, transacciones, tarifas y 155 ventanas finitas de precios, 66.513 velas. Nueve ventanas sin barras. Se comprobó que los 15.110 cierres bid y ask comunes a la caché y a la nueva consulta coincidían. Los archivos privados de precios guardan el minuto UTC de apertura, bid y ask de apertura y bid y ask de cierre. El análisis desplaza el sello al cierre. Se conserva el corte original de LAB-007.

La comprobación anterior usó 642 archivos locales de seis pares del 28 jul al 11 nov. En el primer intento se detectaron 232 filas con alguna cotización cruzada que se excluyeron, sin rellenar. Quedaron 658.030 velas. Se reprodujo el [motor puro](../../../NestServer/src/cascade/cascadeEngine.ts) en orden M1, M5 y M15. El rango del punto medio se aproxima promediando extremos de ambos lados. Se dejaron inactivos stop y objetivo opcionales, con salida por EMA o plazo, sin simular cierres del broker. Se descartaron 253 disparos de calentamiento y de los 1.525 restantes se usaron 1.421 con ventana continua. Son señales simuladas en datos de otra fuente, no operaciones de la cuenta.

Desde la raíz, con los insumos privados y caché local, ejecutar lo siguiente. Los pasos de cálculo no solicitan credenciales ni acceden a la red.

```sh
estudio=investigacion/estudios/LAB-008
privado=investigacion/datos-privados/LAB-008
shasum -a 256 -c "$privado/fuentes.sha256"
shasum -a 256 -c investigacion/datos-privados/LAB-007/fuentes.sha256
(cd "$HOME" && shasum -a 256 -c -) < "$privado/origen-cache.sha256"
python3 -B "$estudio/precios.py"
python3 -B "$estudio/conciliar.py"
python3 -B "$estudio/contrastes.py"
node "$estudio/replay.cjs"
python3 -B "$estudio/replica.py"
python3 -B "$estudio/verificar.py"
PYTHONPATH="$estudio" python3 -B "$privado/informe.py"
node "$privado/test.cjs"
```

| Archivo | SHA-256 |
|---|---|
| Plan | `58dcb3348e8046cfbc61d4bb30c1e7310bf12a36b76665e93096355fdf75cda5` |
| Ampliación | `28b1f0ad9633040ec309284bd90558b7eaab9d20063a046f31f07417319644d2` |
| Réplica | `4438151ca8507035a547394dae8fd917db5182b54640f6b3b85e00300d207d17` |
| Manifiesto de 165 archivos privados | `6918c67b433ec10776e8a9622df8121543d0e6e2ff87c89ecde192480af1db37` |
| Manifiesto de históricos previos | `d0b858245f1473710416c508ace527b214e75d0b46f35dc07a87b9f6934f9fab` |

Revisión interna del mismo autor. [Recálculo separado con decimales](verificar.py) del desenlace de las 330 señales y 1.421 simulaciones, los 36 recorridos y la atribución de los ajustes. Se comprobó el visor en escritorio y móvil para las cuatro ventanas. Se mantuvieron fuera de Git los precios, el extracto de la cuenta, las fichas y el visor. La investigación no alteró la aplicación, los registros ni la estrategia.
