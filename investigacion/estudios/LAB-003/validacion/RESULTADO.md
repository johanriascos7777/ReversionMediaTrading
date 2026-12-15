# LAB-003 · Validación temporal del momento de entrada

**Dictamen del 14 de diciembre de 2026.** El modelo ampliado no demostró una mejora en diciembre. El resultado depende de muy pocos días. Esta prueba pregunta si, entre las señales ya registradas, era posible identificar las oportunas con información al disparar. No determina la rentabilidad de operar Cascada ni la utilidad de confirmaciones observadas minutos después.

## Cohortes y contraste

Se respetó el [diseño congelado](DISENO.md). De 255 alertas quedaron 254 episodios tras conservar el menor ID por clave. Se apartaron las 25 alertas de los días UTC 10 y 11 de diciembre elegidos visualmente y la alerta del 14 sin 30 minutos al corte. Ninguna otra ventana de 30 minutos cruzó la frontera entre desarrollo y prueba. Los 228 episodios restantes se repartieron así.

| Grupo | Universo | Indeterminadas | Evaluables | Oportunas | Prematuras | Fracción oportuna posible en el universo |
|---|---:|---:|---:|---:|---:|---:|
| Noviembre, ajuste | 198 | 10 | 188 | 93 | 44 | 47,0 % a 52,0 % |
| Diciembre, prueba | 30 | 2 | 28 | 14 | 7 | 46,7 % a 53,3 % |

Los límites suponen que ninguna o todas las indeterminadas habrían sido oportunas. No hubo exclusiones por rasgos faltantes entre los determinados. El contraste usa como desenlace «Oportuna» frente a las otras tres categorías determinadas. La definición combina persistencia hasta el minuto 10 y holgura neta previa de hasta un ATR M5. Al valorar ATR como predictor, recordar que también interviene en la etiqueta.

| Predicción en diciembre | Brier, menor es mejor | AUC | Probabilidad media | Frecuencia observada |
|---|---:|---:|---:|---:|
| Tasa de noviembre | 0,2500 | 0,500 | 49,5 % | 50,0 % |
| Control con coste relativo, distancia y hora | 0,2628 | 0,485 | 45,2 % | 50,0 % |
| Control más once rasgos de contexto | 0,2828 | 0,464 | 50,5 % | 50,0 % |

La media prevista por el ampliado casi coincide con la proporción observada, pero sus probabilidades individuales ordenaron mal los casos. Su diferencia de Brier respecto al control fue **+0,0200**. El intervalo percentil descriptivo del 95 % por día fue de -0,0368 a +0,1135. En bloques de dos días fue de -0,0559 a +0,5746. Solo hubo cinco días de prueba con datos y tres bloques dobles, con el ajuste de noviembre fijo. Al retirar el único episodio evaluable del 7 de diciembre, la diferencia cambia a -0,00054. Al retirar un día por vez el máximo fue +0,03696.

Con más de 30 minutos entre señales del mismo par, la diferencia fue +0,0038 en 25 casos (intervalo por día de -0,0701 a +0,1104). Con más de 175 minutos fue +0,0423 en 23 casos (-0,0538 a +0,2305). Estos intervalos son inestables y no establecen equivalencia ni perjuicio concluyente.

## Patrones que merecen réplica

Medianas exploratorias entre oportunas y prematuras. Hay 93 y 44 casos respectivamente en noviembre, pero apenas 14 y 7 en diciembre. La comparación condiciona a que el episodio haya mostrado persistencia favorable dentro de media hora. Por ello no sirve por sí sola como selector de todas las señales.

| Rasgo al disparo | Noviembre O / P | Diciembre O / P |
|---|---:|---:|
| Espacio a EMA100 M5, pips | 9,79 / 6,51 | 10,13 / 7,04 |
| Eficiencia firmada de 15 minutos | 0,219 / 0,089 | 0,142 / 0,095 |
| Cruces de EMA100 M1 en 30 minutos | 1 / 3 | 1 / 2 |
| Distancia firmada a EMA50 M1, unidades de ATR M5 | 0,521 / 0,293 | 0,607 / 0,543 |

En cambio, la ruptura previa cambia de dirección en la comparación de rangos entre oportunas y prematuras (delta de Cliff +0,136 en noviembre y -0,286 en diciembre). Para la caja, diciembre arroja 0. Una eventual recuperación posterior es otra hipótesis. La eficiencia y el menor número de cruces podrían describir la misma falta de oscilación, y el espacio puede depender del instrumento y su volatilidad. Los [15 contrastes exploratorios](rasgos.csv) y las [sensibilidades](metricas.csv) se publican completos. Se necesita un periodo nuevo con suficientes días y una prueba prospectiva para decidir si estos patrones aportan información adicional.

## Reproducción y revisión interna

Desde la raíz, con Python 3, NumPy 2.5.3 y pandas 3.0.6, ejecutar `python3 -B investigacion/estudios/LAB-003/validacion/pruebas.py` y luego `python3 -B investigacion/estudios/LAB-003/validacion/validar.py`. El segundo comando requiere el archivo local `investigacion/datos-privados/LAB-003/mercado.csv` y guarda las probabilidades por fila en su subcarpeta privada `validacion/`. Se comprobó por separado la pertenencia a prueba, la etiqueta desde persistencia y holgura y el Brier y AUC desde las probabilidades. El recálculo reproduce la tabla. Las pruebas sintéticas cubren fuga temporal, duplicados, solapamiento y empates.

- SHA-256 del diseño antes de recibir las etiquetas — `37516efaf8173231590b7b989ad18e39f2ac07137fb043b53f89c3b718d7a42e`.
- SHA-256 del CSV de mercado evaluado — `bb970da4a0656d5ff5f2900206cfd8df133feb3b10ec0abfd4d52f00410f94f2`.
