# LAB-004 · ¿Dirección o facilidad para moverse?

14 dic 2026 · [Hipótesis, literatura y diseño](PLAN.md) · [Índice](../../memoria/INDEX.md). Ampliación de LAB-003 solicitada antes de calcular estos contrastes. Uso exploratorio. El conocimiento previo de los años y la elección de las familias impiden atribuir a los intervalos el valor de una validación prospectiva.

## El control de dirección

Usamos los momentos de [X4](../LAB-002/RESULTADO.md) y los mismos diez cierres posteriores en dos sentidos. En ambos, el precio debe superar por cierre un pip en dos minutos consecutivos. El saldo resta la frecuencia opuesta de la favorable. La dirección opuesta controla la actividad general. No constituye una política de inversión. El saldo permite distinguir, por ejemplo, una alerta que disfruta de recorrido a ambos lados de una que solo se mueve a favor.

| Serie | n | A favor | Opuesto | Ambos | Ninguno | Saldo en puntos e intervalo semanal 95 % |
|---|---:|---:|---:|---:|---:|---|
| X4 2025 | 3.256 | 1.608 | 1.626 | 337 | 359 | -0,55 [-3,79, +2,60] |
| X4 2026 hasta noviembre | 2.866 | 1.378 | 1.298 | 254 | 444 | +2,79 [-0,94, +6,47] |
| Alertas registradas comparables | 115 | 54 | 48 | 6 | 19 | +5,22 [-3,75, +25,71] |

La última serie excluye duplicados, anclas de error superior a un pip y 10 y 11 de diciembre UTC. Corresponde a EUR/USD, EUR/GBP y GBP/USD. La restricción de 60 minutos continuos de historia y diez posteriores deja 6.122 de 6.792 X4. Los modelos con actividad común requieren simultaneidad del triángulo y pierden más filas. No se suman las muestras de LAB-002, 003 y 004 como si fueran independientes. No hay extrapolación a JPY.

En 2026 la persistencia a favor sube del 44,1 % al 58,0 % en el grupo de ATR alto respecto al bajo. La opuesta pasa del 43,2 % al 50,5 %. La diferencia entre saldos es +6,62 puntos, p ajustada 0,821. Una explicación de la mejora aparente es la facilidad para cubrir el coste en mercados más activos. Cambiar un pip por 0,25 ATR deja saldos de -0,49, +2,23 y -0,87 puntos en los tres periodos. [Todas las tasas y controles](tasas.csv).

## Qué sobrevivió al escrutinio

Nueve familias, dos desenlaces, 18 contrastes de 2026. Cada grupo alto supera la mediana de su propio par en 2025. Se ajustan valores p bilaterales por Holm. La aproximación t usa errores agrupados por semana. Los intervalos descriptivos percentiles de 5.000 remuestreos de semanas no están ajustados por multiplicidad. Se usan 52 semanas en 2025, 45 en 2026 y solo cuatro en la cohorte registrada. La corrección no cubre todos los estudios previos ni las indagaciones posteriores. [Familias completas](familias.csv).

- ATR, volatilidad reciente y autocorrelación destacaron para la persistencia favorable. Solo la autocorrelación a un rezago destacó también en el saldo direccional. El grupo alto frente al bajo ganó 12,08 puntos [5,03, 18,85], p ajustada 0,0248 en 2026. En 2025 la diferencia fue 1,35 [-5,27, 7,94]. En la cohorte registrada se invirtió a -16,08 [-44,41, 1,54]. La autocorrelación alta se refiere al corte por par. Puede incluir valores negativos.
- Después de ver ese resultado se inspeccionaron trimestres e instrumentos. Solo en el segundo trimestre de 2026 el intervalo excluye cero entre los cuatro trimestres. En el EUR/GBP registrado hay un único caso alto. La estimación por ese par resulta inservible para tomar decisiones. Posibles explicaciones rivales son el régimen de volatilidad, la frecuencia de cotización, la composición por fuente y la discreción de los retornos. [Desglose posterior](replica_autocorrelacion.csv).
- La deriva de la media tuvo un contraste nominal adverso en el saldo, p ajustada 0,508. El ritmo, concentración de movimientos, aceleración, entropía y actividad común no demostraron una contribución direccional corregida. La actividad común exige las otras dos series y no mide flujo de órdenes.

## Predicción temporal

Ajuste logístico regularizado con datos de 2025. El control incluye coste relativo a ATR, hora cíclica y par. Se agregan los otros ocho rasgos. La estandarización usa únicamente el tramo de ajuste. En 2026, con 2.838 casos, el error Brier de persistencia pasa de 0,2370 a 0,2368. Diferencia -0,0002 [-0,0013, +0,0008]. Para acertar el primer lado entre los 2.394 episodios que alcanzan alguno, el modelo empeora +0,0022 [+0,0007, +0,0038]. Esta última prueba está condicionada a que ocurra un movimiento. No estima la decisión conjunta de actuar. En 115 alertas registradas el Brier de persistencia empeora +0,0042. [Resultados sin redondear](modelos.csv).

**Decisión.** Ninguna selección automática respaldada. El patrón de autocorrelación se archiva como inestable. Priorizar una réplica que controle la fuente y la volatilidad, sin convertir esta variable en filtro. [LAB-005](../LAB-005/RESULTADO.md) cambia el denominador e incluye los desequilibrios sin disparo.

## Reproducción

Desde la raíz, una vez obtenidos los insumos descritos en [LAB-003](../LAB-003/METODO.md), ejecutar `python3 -B investigacion/estudios/LAB-004/actividad.py --registrada` y `python3 -B investigacion/estudios/LAB-004/robustez.py`. La semilla semanal es 31415. El archivo privado `actividad.csv` guarda los eventos, las nueve características y ambos desenlaces por coste. El valor 99 en un tiempo indica ausencia en diez minutos.
