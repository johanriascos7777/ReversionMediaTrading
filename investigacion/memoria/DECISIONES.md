# Decisiones del laboratorio

[Inicio](../README.md) · [Estudios](INDEX.md) · [Hipótesis](HIPOTESIS.md)

## 22 de diciembre de 2026 UTC · Separar la llegada a la EMA del orden del recorrido

[LAB-009](../estudios/LAB-009/RESULTADO.md) distingue la EMA100 M5 móvil, su nivel al disparo y cuál de dos distancias iguales se alcanza antes. El cruce de M1 puede preceder un toque breve o una llegada tardía con el precio aún en contra. Conservar el nivel inicial para la evaluación junto a la holgura anterior al toque.

Los dos criterios de alcance se combinaron después de ver las siete fichas. En 402 señales de la simulación previa de 2026 que pasan ambos, hubo 200 primeras llegadas al lado de la alerta, 201 al lado opuesto y un empate con dos medias móviles simétricas. Mantener Cascada sin cambios. Una nueva prueba deberá medir el primer lado, el coste de los descartes y la persistencia en un periodo sin examinar.

## 22 de diciembre de 2026 UTC · Usar el lado de salida de Capital al evaluar el giro

[LAB-008](../estudios/LAB-008/RESULTADO.md) observó menor frecuencia de dos cierres favorables tempranos con spread de al menos medio ATR5. La reducción también aparece en el sentido opuesto. Se conserva el coste relativo como medida descriptiva. Descartar todas esas entradas habría omitido 22 tramos verdes de un minuto en 44 posiciones.

Los dos criterios de forma y cruce no mostraron una mejora estable. Conservar el disparo y el plazo. Para medir coste, separar la primera cotización del seguimiento de la cotización al disparar. Contar los ajustes efectivos por separado, con calendario y cuenta verificados. La demo registró diez ajustes de fin de semana que difieren de la guía general. No aplicar sus importes o calendario a otra cuenta.

## 22 de diciembre de 2026 UTC · Distinguir la espera de la falta de seguimiento

[LAB-007](../estudios/LAB-007/RESULTADO.md) separó 17 casos con seguimiento suficiente sin verde al plazo y 15 con cobertura insuficiente. Se observaron retornos tardíos en una reconstrucción de mercado con costes supuestos. En muchos hubo una nueva extensión en contra. La distancia al verde al minuto diez se asoció con la demora a treinta minutos. Al plazo, la diferencia perdió precisión y cambió de signo al retirar las fichas elegidas.

Mantener Cascada y el plazo actuales. La próxima comprobación debe separar coste, movimiento y distancia de salida, medir los verdes duraderos que se perderían y conservar las interrupciones como desenlaces desconocidos. El corte a A400 se usó para exploración. La réplica de LAB-006 sigue pendiente en fechas sin examinar.

## 15 de diciembre de 2026 · Un único lugar de consulta

El laboratorio se mantiene en `investigacion/` dentro de `main`. El [plan de nueve puntos](../estudios/LAB-006/TABLERO.md) se puede consultar sin conexión. Jira conserva las tareas. Confluence queda en pausa y los dos PDF previos se conservan para consulta local. Las cinco Skills permanecen en `.agents/skills/` para que Codex pueda encontrarlas.

Cada estudio conserva la metodología y los resultados agregados. Los datos individuales, los informes detallados y el generador con ejemplos de posiciones se guardan fuera de Git. Los enlaces antiguos de Jira que empiezan por `docs/research/lab/` se resuelven desde el [índice local](INDEX.md). Las referencias de Cascada 3TF anteriores a LAB-001 permanecen en [su ubicación original](../../docs/research/cascada-3tf/RESULTADO.md).

### Integridad del traslado

Se conservaron las 142 entradas selladas del 14 de diciembre con sus rutas originales en el [archivo privado del corte](../datos-privados/LAB-003/corte-original-2026-12-14.zip). Para verificarlo, extraerlo en un directorio temporal vacío y ejecutar allí `shasum -a 256 -c research-data/LAB-003/integridad.sha256`. No extraer el archivo sobre el proyecto.

En una copia aislada se reprodujeron LAB-002 a LAB-005. Los 17 CSV de resultados agregados coincidieron byte por byte. El inventario de LAB-001 conserva las huellas de las fuentes y actualiza su ubicación. La prueba confirma que el traslado conserva los resultados anteriores. La reserva prospectiva queda sin abrir.

## 14 de diciembre de 2026 · Conservar el disparo de referencia

[LAB-002](../estudios/LAB-002/RESULTADO.md) y [LAB-003](../estudios/LAB-003/RESULTADO.md) muestran que el horizonte, la demora y el coste alteran la interpretación de la señal. [LAB-004](../estudios/LAB-004/RESULTADO.md) y [LAB-005](../estudios/LAB-005/RESULTADO.md) dejan abierta la estabilidad de la ventaja entre periodos y pares. Falta replicar los resultados en semanas nuevas y medir las oportunidades perdidas.

Se mantiene Cascada v3 sin cambios. Una modificación futura de la aplicación requiere una propuesta respaldada por evidencia, autorización expresa y trabajo en una rama separada.
