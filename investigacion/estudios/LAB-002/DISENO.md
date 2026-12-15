# LAB-002 · ¿Cuánto del giro se consume antes de poder actuar?

**Propuesta del 14 de diciembre de 2026, sin ejecutar.** Investigación exploratoria motivada por [LAB-001](../LAB-001/RESULTADO.md). Los tiempos y costes de abajo son supuestos de investigación. No cambian el alertador ni definen instrucciones para operar.

## Pregunta y explicación rival

Una alerta puede parecer mala por dos motivos opuestos. El precio aún sigue en contra tras el cruce, o ya revirtió y queda poco recorrido cuando llega el aviso. La observación visual del trader sobre la EMA50 sugiere lo segundo. La espera por un retesteo sugiere lo primero. Antes de ensayar filtros, mediría ambas trayectorias dentro del mismo episodio.

**Predicción.** En una misma señal, desplazar dos minutos la referencia de precio reducirá la proporción de episodios con movimiento favorable persistente en los primeros diez minutos desde el cruce. La espera podría, en cambio, mejorar la referencia en casos de extensión adversa inicial. Una explicación rival de cualquier caída es disponer de menos minutos para observar el giro.

## Diseño propuesto

1. **Muestra.** Empezar con EUR/USD M1 del manifiesto para contrastar Python y TypeScript y luego examinar por separado EUR/GBP y GBP/USD. Datos de 2025 y 2026 ya vistos, solo exploratorios. Sin extrapolar a JPY. Usar los disparos de una única referencia v3 X4 congelada, con su versión y reglas de ocupación declaradas. Ambas alternativas reciben la misma lista. Informar episodios solapados y las diferencias de fidelidad. No usar la intersección de dos simuladores como filtro de calidad.
2. **Reloj.** Definir t0 en el cierre M1 del cruce. Comparar A, referencia teórica al cierre t0, y B, referencia al cierre t0 + 2 min. Es un escenario de sensibilidad inspirado en los retrasos observados. No reproduce precios de ejecución. Exigir 12 cierres M1 consecutivos posteriores a t0 para la comparación completa. Reportar ventanas incompletas por separado, incluyendo fin de semana. No rellenar minutos. La ventana de observación sigue aun si el contrato de referencia finaliza antes.
3. **Medida primaria.** Para cada alternativa calcular en cierres estrictamente posteriores a su referencia el avance en pips, positivo a favor de la alerta, menos el coste total supuesto una sola vez. Usar inicialmente los costes del estudio C3-04 de 0,8 / 1,2 / 1,3 pips en EUR/USD, EUR/GBP y GBP/USD respectivamente. Contar si hay dos cierres M1 consecutivos con valor estrictamente positivo hasta t0 + 10 min inclusive. Dos cierres son una aproximación discreta a persistencia. No prueban un minuto continuo en verde ni equivalen a las fases de Capital.
4. **Contraste.** Estimar la diferencia en puntos porcentuales B menos A sobre las mismas alertas. Publicar la tabla de ambos, solo A, solo B y ninguno. Conservar incluso los episodios en que ya hubo oportunidad antes de B. Repetir dando diez minutos a cada alternativa, hasta t0 + 12 para B. Si la pérdida solo aparece con plazo común, no atribuirla a peor precio de entrada.
5. **Mecanismo.** Descomponer el cambio de brecha en avance firmado del precio hacia la EMA100 M5 inicial y desplazamiento de la propia EMA. Informar tiempo al primer cierre positivo, excursión adversa previa por cierres, mejor avance y cuándo ocurrió, minutos positivos observados y ausencia de verde dentro de la ventana. El máximo futuro sirve para describir el resultado. Para clasificar al disparar probar después, en otra ficha, variables conocidas en t0 como la antigüedad del extremo y el espacio restante.
6. **Robustez.** Separar periodos y pares, comparar con coste de un pip y repetir con bloques por semana que conserven los pares juntos. Informar número de bloques, exclusiones y dependencia de semanas extremas. Los casos sin precio observable permanecen desconocidos. Para los límites, permitir que cada par de resultados faltante cambie la diferencia en cualquiera de los dos sentidos.

## Lectura y límites

| Trayectoria medida | Interpretación que se investigaría | Qué podría desmentirla |
|---|---|---|
| Solo A favorable | Se consumió recorrido al esperar | La diferencia desaparece al igualar tiempo de exposición |
| Solo B favorable | Posible señal prematura | La ventaja aparece únicamente al extender el horizonte |
| Ambas favorables | Ventana relativamente tolerante | El coste o una excursión adversa importante cambia la lectura |
| Ninguna favorable | Oportunidad insuficiente bajo el criterio | Ocurrió un verde breve entre cierres o más tarde |
| Datos incompletos | Indeterminada | Una serie independiente cubre los minutos faltantes |

**Criterio de avance propuesto.** Si B no queda por debajo de A de forma consistente al igualar exposición, se debilita la hipótesis de pérdida por precio. Si el efecto persiste, comprobar que no dependa de un solo par o periodo antes de diseñar una réplica. No decidir un filtro con estas muestras. Para una prueba confirmatoria faltan fijar la magnitud mínima útil para el trader, la precisión buscada, los cortes temporales intactos y la regla de parada.

**Siguiente paso operativo de investigación.** Fijar la versión de referencia y conciliar los desacuerdos del replay que cambian la lista de entradas. Para contrastar con las alertas efectivamente emitidas se necesita una serie independiente que cubra t0 y el horizonte completo, con hora de disponibilidad, cotizaciones bid/offer cuando existan y trazabilidad del transporte. La base actual aporta fases tras la apertura. No se autorizó ni se inició una recolección nueva.

[Volver al registro](../../memoria/INDEX.md)
