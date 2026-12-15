# LAB-004 · ¿Dirección o facilidad para moverse?

Ampliación solicitada el 14 de diciembre, antes de observar los nuevos contrastes. Se conserva LAB-003. Las capturas quedan fuera del descubrimiento. No se optimiza Cascada. La unidad es un disparo de la réplica histórica X4 de LAB-002, con el mismo t0 de cierre. La serie de alertas MySQL se usa después como contraste de transporte, no como conjunto de entrenamiento. En años ya inspeccionados las pruebas son exploratorias.

Hipótesis principal propia. El coste fijo hace más fácil superar un pip en mercados que se mueven mucho, incluso si el lado elegido carece de ventaja. Para cada alerta se miden dos cierres seguidos por encima del coste en 10 minutos, primero en la dirección de Cascada, después en la opuesta sobre los mismos precios. Informar ambas, ninguna y la diferencia pareada. Verificar el efecto de sustituir el pip por 0,25 ATR de M5 en ambos lados. La dirección espejo es un control de actividad y asimetría, no una alternativa de inversión ni una prueba de beneficio.

## Hipótesis adicionales y control del descubrimiento

Construir rasgos exclusivamente con cierres conocidos en t0. Conservar al menos 60 minutos de pasado continuo y 10 de futuro. Comparar la tasa de persistencia entre mitades alta y baja con corte en la mediana de 2025 por par. Estudiar aparte el saldo a favor frente a la dirección opuesta. Familias con predicción de mayor actividad o ventaja que puede resultar falsa.

1. ATR5 alto, más oportunidades de superar un coste fijo en ambos sentidos.
2. Volatilidad realizada M1 de los últimos 15 minutos alta, incluso para el mismo ATR5.
3. Aceleración de volatilidad de los últimos 10 minutos frente a los 50 anteriores. La actividad reciente puede persistir.
4. Concentración de variación en desplazamientos aislados frente a movimientos repartidos, mediante diferencia relativa entre variación cuadrática y bipotencia de 60 retornos. Es una medida exploratoria de concentración, no un test formal de saltos.
5. Autocorrelación M1 a un rezago sobre 60 retornos. Posible alternancia tras un impulso.
6. Cambio de ritmo firmado en los últimos cinco minutos frente a los cinco anteriores. Posible agotamiento.
7. Movimiento de la media M5 a favor de la operación durante 30 minutos, frente al propio movimiento del precio.
8. Entropía de signos en 30 minutos. Posible diferencia entre un desplazamiento ordenado y uno fragmentado.
9. Intensidad relativa de los otros dos pares del triángulo en los últimos 15 minutos frente a los 60 anteriores. Un entorno agitado común puede importar incluso sin información direccional adicional. No tratar los tres precios como tres apuestas independientes.

Contrastar cortes fijos en 2026 anterior al despliegue por bloques semanales conjuntos y después, cuando sea comparable, en las alertas observadas de los tres pares originales. Para 18 comparaciones de 2026 ajustar p bilaterales por Holm. No trasladar resultados al yen sin su propia réplica. Probar capacidad adicional con regresión logística regularizada entrenada en 2025, evaluada en 2026, frente a contexto simple de ATR, hora UTC cíclica y par. Evaluar por separado persistencia favorable y llegar antes que el espejo entre episodios que tocan algún lado. Brier menor es mejor. Separar mejora de calibración del verde y predicción del lado. No intervenir en la aplicación.

## Fuentes que motivan las pruebas

- [Andersen y Bollerslev, 1997](https://doi.org/10.1016/S0927-5398(97)00004-2) estudian periodicidad intradía y persistencia de volatilidad. Por ello se controla la hora y se compara actividad reciente con la anterior.
- [Barndorff-Nielsen y Shephard, 2004](https://doi.org/10.1093/jjfinec/nbh001) estudian variación bipotencia y saltos. La ventana corta y los precios discretos impiden trasladar sus garantías asintóticas directamente a este diagnóstico.
- [Commonality in FX liquidity](https://www.sciencedirect.com/science/article/pii/S1544612320304220) motiva medir actividad compartida. La volatilidad de precios no mide directamente liquidez o flujo de órdenes.
- [Sullivan, Timmermann y White, 1999](https://doi.org/10.1111/0022-1082.00163) motivan contabilizar el universo completo de reglas ensayadas. Usamos Holm para la familia declarada, sin atribuirle las propiedades de su Reality Check.

Las referencias motivan el diseño. Ninguna valida Cascada.
