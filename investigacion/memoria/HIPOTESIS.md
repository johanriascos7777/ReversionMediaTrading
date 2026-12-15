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

Al revisar una hipótesis, registrar fecha, corte, contraste, objeción y decisión en la [ficha del estudio](FICHA.md). Enlazar la revisión aquí sin borrar el resultado inicial.
