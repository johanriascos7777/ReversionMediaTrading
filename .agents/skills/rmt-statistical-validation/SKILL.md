---
name: rmt-statistical-validation
description: Revisa críticamente una hipótesis, un backtest, una tasa de verdes o un veredicto de IA de Cascada v3. Úsala para detectar sesgos de selección, fugas temporales, dependencia entre pares y muestras insuficientes antes de aceptar conclusiones.
---

# Intentar refutar una conclusión

Recupera en el [índice](../../../investigacion/memoria/INDEX.md) el diseño fechado y las modificaciones. Si solo existe el resultado, trátalo como exploración. Escribe primero qué error podría invertir el signo observado y qué prueba lo revelaría.

## Antes de estimar

- Reconstruye los denominadores desde el origen. Cruces, filas de alerta, episodios, aperturas y fases son unidades distintas. Revisa repeticiones tras reinicio, intentos fallidos, bloqueos, caídas de seguimiento y selección manual. Una posición sin fase puede tener seguimiento ausente. Un contrato interrumpido por broker deja sin observar la trayectoria hipotética restante.
- Para «verde antes de T», cuenta verdes confirmados hasta T, observados sin verde hasta T y desconocidos. Da límites descriptivos con los desconocidos como ninguno o todos, además del análisis de casos completos. Verifica si el fin depende de la trayectoria antes de emplear un método de censura. Una mediana calculada solo entre verdes responde a una pregunta condicional.
- Comprueba que entradas, señales y covariables estaban disponibles en el reloj elegido. Evita desenlaces, auditorías retrospectivas y veredictos tardíos como predictores del cruce. Revisa la frontera DEV/VAL por ventana completa de resultado. Aparta del entrenamiento los episodios cuyo resultado alcance la prueba. Un año ya inspeccionado sirve para explorar o replicar, no como reserva intacta.

## Al juzgar

- Estima diferencias emparejadas cuando corresponda. Conserva en un mismo bloque temporal alertas relacionadas por estirón o exposición simultánea a una divisa. Si usas remuestreo, declara tamaño y número de bloques, semilla y sensibilidad a otra duración. Con pocos bloques o categorías muy raras, informa conteos e incertidumbre y limita el alcance.
- Contrasta la mejora con el control simple y el efecto mínimo acordado. Informa cobertura perdida, cola adversa, diferencias por periodo y sensibilidad a coste, latencia y casos ambiguos. Cuenta también variantes fallidas y cortes inspeccionados. Si se escogió el mejor a posteriori, exige confirmación en datos nuevos para esa afirmación o justifica el tratamiento de comparaciones múltiples.
- En X0 y X4 comprueba `busy` en `riesgo.py` antes de llamarlas muestras emparejadas. En la IA, compara a igual cobertura y desde una hora de disponibilidad demostrable. No trates «dudosa» ni los veredictos ausentes como «no tomar».

Devuelve a la ficha el recálculo, principal objeción, contraejemplo o prueba de sensibilidad, dictamen y condición de reapertura. Distingue fallo del criterio, falta de precisión y datos inválidos. Si el mismo modelo diseñó y revisó, deja constancia de revisión interna.
