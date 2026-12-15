# LAB-005 · La selección anterior al disparo

**14 dic 2026.** [Diseño fijado antes del cálculo](PLAN.md) · [Etapas por par](etapas.csv) · [Análisis posterior](sensibilidad.csv) · [Índice](../../memoria/INDEX.md).

**Resultado.** La hipótesis de que Cascada reconoce un desequilibrio interesante antes de distinguir su madurez sigue abierta. El saldo direccional al comienzo es algo mayor que el de los minutos de control en los dos años. Cada intervalo anual admite cero. Una parte considerable de la diferencia depende de EUR/GBP. Hay episodios que ya avanzaron y otros que se extendieron más antes del mismo tipo de cruce. Esa heterogeneidad no indica por sí sola cuándo actuar.

## Qué se comparó

Una auditoría restringida a las alertas omite las oportunidades que nunca cruzaron. Reconstruimos una población distinta con los datos de LAB-002, sin yen. El primer extremo de al menos 3 ATR5 con las medias ordenadas, espacio de 4 pips y precio aún en el lado extendido de la EMA100 M1 abre una ventana de investigación. Se evita iniciar otra en los 90 minutos siguientes en el mismo par. Se exige precalentamiento, 180 minutos previos continuos y 70 posteriores, sin completar huecos. Las medias superiores se evalúan antes del minuto de disparo, como en la secuencia del motor. Se usan velas completas. Puede haber diferencias respecto al motor tras huecos.

Se compara qué cierre alcanza antes un avance o una extensión adicional de un ATR5 inicial en 60 minutos. El saldo vale +1 si primero avanza, -1 si primero se extiende y 0 si ninguna barrera se alcanza. El control recibe la misma dirección a un minuto con igual símbolo, semana y hora UTC, escogido por el ATR más cercano sin consultar su resultado. Se exige separación superior a 70 minutos entre registros. El control puede caer antes o después, incluso en otra oportunidad. No es una predicción disponible entonces. No controlamos día de la semana, noticias, tendencia completa ni spread. El contraste mide orden de barreras por cierres sin costes.

| Año | Inicios | Ventanas válidas | Emparejadas | A favor / en contra | Control a favor / en contra | Exceso en puntos e intervalo del 95 % |
|---|---:|---:|---:|---:|---:|---|
| 2025 | 3.901 | 3.536 | 3.469 | 1.718 / 1.615 | 1.650 / 1.669 | +3,52 [-0,94, +8,23] |
| 2026 | 4.253 | 4.199 | 4.190 | 2.097 / 1.920 | 2.001 / 1.963 | +3,32 [-0,69, +7,29] |

Hay 419 inicios sin 70 cierres continuos posteriores y 76 ventanas completas sin control. En 2025 hubo cinco reutilizaciones de controles y en 2026 once. En el percentil 90 el desajuste absoluto de ATR relativo al inicio fue 17,4 % y 17,1 %. Se remuestrean 52 y 45 semanas con todos los símbolos juntos. Los episodios pueden mantener dependencia entre semanas. Los cortes de año y la mezcla por par limitan la estabilidad.

**Sensibilidades posteriores.** Combinando 7.659 pares, la diferencia es +3,41 puntos [+0,32, +6,53]. Entre los 6.352 con diferencia relativa de ATR hasta 10 % respecto del control es +4,03 [+0,76, +7,34]. Sin EUR/GBP cae a +1,33 [-2,49, +5,33] y en 2026 a -0,03 [-5,10, +4,89]. EUR/GBP por separado arroja +4,90 [-3,22, +12,94] en 2025 y +15,02 [+7,61, +22,64] en 2026. Se eligió inspeccionar ese par tras ver los resultados. La afirmación de que aporta una ventaja estable requiere otro periodo. Los intervalos posteriores no corrigen la selección.

## El recorrido que precede a la señal

Se busca durante una hora el primer cruce estricto de M1 que conserva abanico, espacio y estirón en 60 cierres. No se simula la ocupación de contratos. Comprobar la coincidencia exacta con X4 por par, lado y cierre evita confundir candidatos sintéticos con señales emitidas.

| Durante la primera hora | 2025 | 2026 |
|---|---:|---:|
| Sin cruce compatible | 1.449 | 1.902 |
| Con cruce | 2.087 | 2.297 |
| Coincidencias exactas con X4 | 1.397 | 1.517 |
| Mediana de tiempo hasta el cruce | 21 min | 19 min |
| Avance mediano al cruzar, ATR inicial | 0,84 | 0,73 |
| Con extensión adversa de un ATR hasta el cruce | 614 | 701 |
| Con avance de un ATR hasta el cruce | 911 | 864 |

Los dos últimos conjuntos pueden coincidir. No confundir deterioro temporal con invalidación irreversible. En 2026, del total de 4.199 inicios observables, 1.949 muestran dos cierres consecutivos favorables netos de un pip en los diez minutos siguientes. Entre los 2.297 que cruzaron se observan 1.166 desde el inicio y 1.044 desde el cruce. En 2025 son 1.750 del total y 1.147 frente a 1.019 entre los que cruzaron. Condicionar a un cruce posterior selecciona artificialmente los rebotes. No puede usarse para justificar adelantar entradas. Tampoco se debe restar el saldo de LAB-004 del de LAB-005, ya que cambian los tiempos, eventos, barreras y costes.

**Interpretación rival.** Un rebote de precio, el desplazamiento de las medias y la reducción de volatilidad pueden reducir el desequilibrio por vías distintas. La dirección elegida podría explicar menos de lo que explica la facilidad de moverse. Registrar conjuntamente el movimiento del precio y el desplazamiento de la media con sus niveles iniciales congelados, como en el control de LAB-002. Buscar una invalidación que prediga resultados posteriores a su observación en vez de definirla con el peor precio futuro.

**Reproducción.** Con los insumos de [LAB-003](../LAB-003/METODO.md) ejecutar desde la raíz `python3 -B investigacion/estudios/LAB-005/universo.py` y `python3 -B investigacion/estudios/LAB-005/sensibilidad.py`. El primero genera el archivo privado `inicios.csv`. El segundo exige separación temporal y coincidencia de semana y hora. Se usan los mismos bloques y semilla de LAB-004.
