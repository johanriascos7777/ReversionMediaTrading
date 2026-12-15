---
name: rmt-quant-research
description: Convierte observaciones del trader sobre el timing de Cascada v3 en hipótesis y experimentos cuantitativos con controles. Úsala al diseñar comparaciones de confirmación, retesteo, espacio restante, coste o valor incremental de la IA.
---

# Diseñar con una explicación rival

Lee la misión del README, el [índice del laboratorio](../../../investigacion/memoria/INDEX.md) y la sección relevante de [Cascada 3TF](../../../docs/research/cascada-3tf/RESULTADO.md). Antes de repetir una idea identifica qué evidencia nueva o diferencia medible justifica reabrirla. Usa la [ficha](../../../investigacion/memoria/FICHA.md) para preservar el diseño anterior a los resultados.

- Formula una predicción con dirección, instante de disponibilidad, unidad de análisis, coste y condición que la refuta. Si parece que un nuevo indicador detecta agotamiento, prueba si solo redescubre distancia a EMA, volatilidad, tiempo desde el extremo o demora. Para aislar movimiento del precio frente a desplazamiento de la media, compara avance firmado hacia la EMA5 **inicial** y reducción de la brecha **móvil** por separado.
- Elige el reloj de la pregunta. Calidad del cruce requiere seguimiento de mercado independiente de abrir o cerrar. Oportunidad de uso requiere un instante factible y cotización disponible. Experiencia demo requiere fases. Fija el horizonte común, definición de verde y coste antes de comparar. Registra primer verde, persistencia, holgura previa, mejor momento y ausencia de verde con cobertura. Distingue toque, duración y resultado de salida.
- En una regla de espera compara sobre los mismos episodios el disparo v3, una espera fija comparable y la confirmación propuesta. Conserva alertas sin confirmación, movimientos consumidos durante la espera y cobertura por alternativa. Nunca elijas el mejor precio posterior como entrada. Si el bloqueo por contrato cambia las próximas alertas, informa por separado el efecto sobre episodios comunes y la simulación completa de cada política.
- Para el copiloto separa la calidad de su lectura del tiempo que tarda. Compara con una referencia simple que reciba la misma información al mismo instante. Declara abstenciones, falta de respuesta y versión de modelo o instrucciones si se conocen. Si una variable nació más tarde, formula otra pregunta desde ese instante.

Entrega al validador la hipótesis, control, alternativa rival, datos ya vistos, partición temporal, métrica primaria, magnitud útil y reglas de descarte. Lo descubierto al ver resultados queda como hipótesis nueva.
