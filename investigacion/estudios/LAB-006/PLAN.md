# LAB-006 · Réplica prospectiva propuesta

**Estado al 14 de diciembre de 2026.** Diseño para discusión. Sin ejecución, automatizaciones ni cambios de estrategia. [LAB-003](../LAB-003/SEGUIMIENTO.md), [LAB-004](../LAB-004/RESULTADO.md) y [LAB-005](../LAB-005/RESULTADO.md) agotaron las fechas de descubrimiento. No contar A289 a A297 como reserva nueva. Antes de consultar resultados posteriores, sellar reglas, horizonte de calendario, mínimo efecto útil y huellas. Acordar con el trader el coste de perder una oportunidad frente a soportar un tramo adverso. Los criterios siguientes son de investigación.

## Pregunta principal

¿El indicio de ventaja al inicio se reproduce en EUR/GBP con semanas nuevas? En LAB-005 el contraste por año admitió cero en el agregado. El resultado agrupado perdió precisión al retirar EUR/GBP, elegido a posteriori. Usar hacia adelante los mismos inicios, espera mínima entre eventos, ventanas continuas, emparejamiento y barreras de LAB-005, sin reajustar definiciones. Contraste primario de diferencia pareada del saldo a 60 minutos en EUR/GBP. Reportar separadamente otros pares y el grupo sin yen. Agrupar semanas compartidas. Estimar con la variación histórica entre semanas cuántas se necesitan para el efecto mínimo antes de fijar el plazo. No detener la observación por significación intermedia. Si no se logra la precisión prevista o si el límite inferior no supera el margen de utilidad acordado, no queda validada la ventaja útil.

## Pregunta secundaria de madurez

Conservar tiempo económico y primer instante observable por separado. Para cada episodio, registrar desde el inicio el avance a favor, la mayor extensión adicional, deslizamiento de la EMA durante el movimiento, coste relativo y edad del extremo. El primer cierre a un ATR en contra define deterioro observable. Puede preceder a una recuperación, por lo que se contrasta la distribución del recorrido posterior sin borrarlo de la muestra. La invalidación definitiva es una hipótesis rival, no una salida del contrato. Incluir eventos sin cruce y caducados. La división en detección, evolución, confirmación e invalidación organiza la auditoría y no impone cuatro estados a la aplicación.

Comparar una referencia de hora, par, ATR, coste y espacio con la incorporación de eficiencia a 15 minutos y número de cruces en 30 minutos. Una alternativa es que ambos solo describan un precio poco oscilante o una fuente con menor frecuencia de actualización. Medir por separado el saldo frente al sentido opuesto y el Brier de oportunidad a diez minutos, con purga al menos igual al mayor horizonte utilizado. La autocorrelación se conserva como hipótesis secundaria inestable. Contabilizar el número de pruebas y ajustar la familia secundaria por Holm. No reabrir filtros visuales con nuevos umbrales usando los mismos resultados.

## Requisitos para cambiar el dictamen

1. Reproducir el contraste frente a un control comparable en semanas futuras. Un efecto estadístico pequeño puede ser inútil tras costes.
2. En cada confirmación comparar cobertura, retroceso adverso alto, persistencia, éxitos perdidos y ganados, tanto con igual exposición como a plazo común. Comparar además con esperar el mismo tiempo. Usar precios ejecutables disponibles si existen y distinguir el primer cierre tras el procesamiento de la recepción humana.
3. Mantener estimaciones separadas para señal y ejecución, con límites por huecos y ofertas ausentes. El precio de aprobación del broker, la entrega de Telegram y una serie bid/ask histórica completa no quedaron verificados. No inferirlos de muestras espaciadas.
4. Si la confirmación mejora entre los aceptados, pero no compensa la pérdida de oportunidades o agrava la cola adversa por encima del límite acordado, mantener la referencia. Si solo funciona en una fuente o par, acotar la conclusión. Todo resultado se documentará antes de considerar una propuesta de cambio.

No se contempla alterar la aplicación en esta ficha. Si para resolver la disponibilidad exacta hiciera falta instrumentación, presentar primero la discrepancia de relojes, el dato que falta, el coste de capturarlo, las consecuencias sobre privacidad y carga, y solicitar autorización expresa.
