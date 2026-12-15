---
name: rmt-signal-forensics
description: Reconstruye episodios de Cascada v3 y operaciones demo para distinguir una alerta prematura, una llegada tardía, un verde fugaz y una trayectoria incompleta. Úsala para investigar casos, fases de holgura, capturas o desacuerdos entre el gráfico y el broker.
---

# Reconstrucción de un giro

Localiza el caso en el [registro](../../../investigacion/memoria/INDEX.md) y consulta la misión del README. Usa el ID de alerta para distinguir hora COT de UTC y conservar la cadena de intentos. Sin vínculo exacto, anota el grado de incertidumbre.

1. **Oculta el desenlace.** Reconstruye hasta el cierre M1 que disparó. Lee en `features` las tres EMA100, `atr5`, `stretchAtr5`, `roomPips`, `ema15Pips` y `extreme`. `elasticity_m5` de v3 contiene el estirón máximo firmado a favor del lado buscado. `distance_atr` corresponde a la distancia al disparar. Con velas cerradas calcula cuánto cedió el precio desde el extremo y cuánto espacio quedaba a M5. No deduzcas el instante del máximo a partir de su valor.
2. **Separa escenas.** Distingue señal teórica, procesamiento, decisión, apertura y seguimiento. Para cada hora usa solo lo visible entonces. Distingue precio medio de Twelve Data del bid/offer ejecutable y del precio de entrada. Para un rechazo o bloqueo, el recorrido hipotético requiere velas independientes. Con OHLC deja indeterminado el orden intraminuto si dos niveles se tocan.
3. **Revela la trayectoria.** Por modelo y posición ordena `execution_pnl_phase` por `seq`. Verde requiere P&L > 0. Registra espera, peor extremo rojo *anterior* al primer verde, primera duración, mayor tramo y tiempo acumulado en verde, máximo verde con `extreme_at` y tiempo hasta él. Distingue el peor momento global. Sin verde deja la espera sin valor e informa cuánto se observó. Señala `gap_sec`, retraso del seguimiento y último dato. No atribuyas color al tiempo sin lectura. Usa `execution_pnl_sample` para contrastar precios, pues el muestreo por minuto puede omitir tramos cortos.
4. **Busca un contraejemplo.** Empareja otro episodio del mismo par con dirección, sesión, ATR y espacio similares. Distingue continuación adversa tras el cruce, giro oportuno consumido antes de poder actuar, recuperación breve y evidencia insuficiente. Si los datos no distinguen las explicaciones, conserva ambas.

Contrasta anotaciones retrospectivas con [las reglas visuales](../../../docs/reglas-del-trader/checklist-de-validacion.md) y [observaciones fechadas](../../../docs/refactor/OBSERVACIONES.md). Para el toque de EMA50 identifica primero la temporalidad. Para un retesteo fija el nivel con datos anteriores a la ruptura.

Entrega una cronología con fuente, hechos observados, inferencias, dato faltante decisivo y una hipótesis refutable. Evita extrapolar frecuencia a partir de capturas elegidas.
