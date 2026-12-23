# Hipótesis sobre la madurez de Cascada

[Inicio](../README.md) · [Plan de LAB-006](../estudios/LAB-006/TABLERO.md) · [Decisiones](DECISIONES.md)

Registro inicial del 15 de diciembre de 2026. Las preguntas nacieron del histórico ya estudiado. Se conserva cada identificador para distinguir una hipótesis revisada de una prueba independiente.

| ID | Hipótesis | Evidencia al abrir el registro | Qué la pondría a prueba |
|---|---|---|---|
| H-001 | Esperar dos minutos mejora la persistencia. | [LAB-002](../estudios/LAB-002/RESULTADO.md) no mostró una mejora general con igual exposición. | Comparar la confirmación con una espera de duración comparable y contar éxitos ganados y perdidos. |
| H-002 | La volatilidad ayuda a acertar la dirección. | [LAB-004](../estudios/LAB-004/RESULTADO.md) encontró que puede facilitar el movimiento en ambos sentidos. | Medir el saldo frente al sentido opuesto con costes relativos al rango. |
| H-003 | La autocorrelación anticipa la dirección. | [El signo cambió entre periodos](../estudios/LAB-004/replica_autocorrelacion.csv). | Mantener los cortes originales y contrastar por par y semana. Es una hipótesis secundaria. |
| H-004 | El desequilibrio inicial en EUR/GBP aporta una ventaja direccional. | [LAB-005](../estudios/LAB-005/RESULTADO.md) identificó el par después de ver los resultados. | Repetir el saldo a 60 minutos en semanas sin examinar, según [LAB-006](../estudios/LAB-006/PLAN.md). |
| H-005 | Recuperar una zona y la EMA100 M1 aporta información adicional. | En [LAB-003](../estudios/LAB-003/RESULTADO.md) solo hubo diez reingresos estrictos analizables. | Fijar la zona antes del desenlace y comparar con el cruce original, el tiempo de espera y la cobertura. |
| H-006 | Perder impulso reduce la siguiente extensión adversa. | [LAB-006B](../estudios/LAB-006/TABLERO.md) está pendiente. | Igualar extensión y volatilidad. Contrastar la hipótesis rival de un mercado más lento. |
| H-007 | Cascada detecta el desequilibrio antes de reconocer su madurez. | [LAB-005](../estudios/LAB-005/RESULTADO.md) observó trayectorias heterogéneas antes del cruce. | Separar la ventaja al inicio del momento del giro. Conservar las oportunidades sin alerta y las que caducaron. |
| H-008 | La distancia hasta la EMA100 M5 en relación con la actividad reciente y la habitual de esa hora anticipa el alcance en 175 min. | [LAB-009](../estudios/LAB-009/RESULTADO.md) observa más toques cuando la meta es cercana. También se cubre la distancia en contra. | En semanas nuevas comparar el error de probabilidad con el control de distancia, el orden de dos barreras simétricas, la cola adversa y los aciertos omitidos. |

**Revisión de H-006 y H-007, 22 de diciembre de 2026 UTC.** [LAB-007](../estudios/LAB-007/RESULTADO.md) observa extensiones adversas antes de retornos tardíos. Entre posiciones a distancia similar al minuto diez, la mejora desde el minuto cinco no mostró una separación estable a treinta minutos. La madurez al disparo sigue abierta.

**Revisión de H-002, H-006 y H-007, 22 de diciembre de 2026 UTC.** [LAB-008](../estudios/LAB-008/RESULTADO.md) observa que un spread alto en relación con ATR5 dificulta cubrir costes en ambos sentidos. Los mínimos crecientes o máximos decrecientes cambiaron de efecto entre periodos. El cruce más allá de medio spread tampoco añadió precisión estable. En la próxima prueba distinguir continuación adversa de rebote insuficiente para cubrir el spread.

**Revisión de H-006 y H-007, 22 de diciembre de 2026 UTC.** [LAB-009](../estudios/LAB-009/RESULTADO.md) no encuentra una ventaja direccional reproducible con distancia, actividad horaria ni confirmación de medio recorrido. El histograma MACD orientado no mejora de forma concluyente en las alertas de tabla. Distinguir la probabilidad de tocar de la probabilidad de llegar primero.

Al revisar una hipótesis, registrar fecha, corte, contraste, objeción y decisión en la [ficha del estudio](FICHA.md). Enlazar la revisión aquí sin borrar el resultado inicial.
