# LAB-003 · Trayectorias y momento del disparo

14 de diciembre de 2026 · Revisión feb4428b244179d5cbe5c000c8cf8fd8b096c4d8 · Investigación interna exploratoria. [Plan original](PLAN.md) · [Ejecución](ejecucion/INFORME.md) · [Validación](validacion/RESULTADO.md) · [Reproducción y diccionario](METODO.md) · [Índice](../../memoria/INDEX.md).

**Decisión.** Conservar el disparo como referencia. Los resultados no justifican exigir otra confirmación. Hay señales de retorno breve, otras con recuperación diferida después de una extensión y otras sin respuesta observable. El coste, la duración elegida y el precio disponible cambian la etiqueta. Las cinco categorías son una forma de describir un horizonte. Una etiqueta por sí sola no identifica un mecanismo.

## Cobertura y población

Desde 12 nov 16:45 UTC hasta A289 del 14 dic 05:57 UTC. Se preservaron las 254 filas anteriores y la nueva. Último cierre de mercado permitido a las 06:02 UTC. Ejecución capturada a las 06:04:36 UTC. Se emplearon las fuentes locales y la API histórica del proveedor. El [visor individual](../../datos-privados/LAB-003/Auditorias-Cascada.html) y el [CSV consolidado](../../datos-privados/LAB-003/episodios.csv) son privados locales. El visor filtra por alerta, posición, par, clase, cobertura o ejecución.

| Cobertura de mercado | Filas | Clasificables a 30 min | Qué se conoce |
|---|---:|---:|---|
| Completa | 228 | 228 | Contexto previo, marcos superiores, precio reconciliado y 175 cierres continuos |
| Parcial | 24 | 12 | 23 ventanas terminan en el cierre de divisas del viernes. A289 dispone de cinco minutos al corte |
| Indeterminada | 3 | 0 | A116, A247 y A262 de EUR/USD con divergencias de 1,1, 1,2 y 1,1 pips |

Las otras 12 indeterminadas a 30 minutos son A130 a A138, A287, A288 y A289. La sesión sigue la convención del panel en UTC. El histórico de EUR/USD muestra una diferencia mediana de 0,2 pips en el disparo frente a prácticamente cero en los otros pares. El motor admite reconstrucciones de origen y latencia distintos. No se puede atribuir cada discrepancia a un origen preciso. No se desplazó el reloj para mejorar el ajuste. La cobertura completa se limita a M1. No garantiza ticks, oferta y demanda, entrega al usuario, equivalencia exacta de EMA ni ejecución.

| Calidad a 30 min | Cerradas | Fallidas | Bloqueadas | Sin vínculo ni bloqueo | Abiertas | Total |
|---|---:|---:|---:|---:|---:|---:|
| Oportuna | 71 | 26 | 8 | 18 | 0 | 123 |
| Prematura | 26 | 13 | 2 | 12 | 0 | 53 |
| Tardía | 6 | 0 | 0 | 1 | 0 | 7 |
| Baja calidad | 36 | 9 | 2 | 10 | 0 | 57 |
| Indeterminada | 8 | 5 | 0 | 1 | 1 | 15 |
| Total | 147 | 53 | 12 | 42 | 1 | 255 |

A194 y A195 del 27 de noviembre son SELL GBP/USD al mismo instante. Contar la primera reduce el análisis a 254 episodios, 249 observables a diez minutos, 239 a treinta y 227 a 175. Todas las comparaciones de confirmación de esta ficha exigen 30 minutos para ambas alternativas. En esas 239 se observan 122 oportunas, 53 prematuras, 7 tardías y 57 de baja calidad. A diez minutos hay 127 persistentes, cinco de ellas con exceso de retroceso previo. A 175 minutos hay persistencia en 31 de 51 de baja calidad y 3 de 7 tardías con ventana completa. El retorno diferido es frecuente entre las que parecían débiles. Carecemos de base para inferir que esperar a que ocurra sea conveniente.

## Los tres expedientes

Las dos compras de GBP/JPY intercambian posiciones al valorar la persistencia inmediata y el recorrido largo. La segunda compra experimentó mayor extensión inicial. En GBP/USD se desconocía cuándo se trazó la zona manual y la recuperación de la EMA100 M1 ya intervenía en la alerta. Son ejemplos seleccionados con el desenlace conocido. La auditoría exige considerar precio, reloj, horizonte y coste por separado.

[Detalle individual de uso local](../../datos-privados/LAB-003/expedientes/RESULTADO.md).

## Ejecución, latencia y costes

| Automáticas cerradas | n | Demora mediana hasta solicitud, s | P90, s | Spread mediano, pips |
|---|---:|---:|---:|---:|
| EUR/USD | 30 | 3 | 5 | 0,7 |
| GBP/USD | 33 | 126 | 151,2 | 1,3 |
| EUR/GBP | 10 | 119 | 138,2 | 2,0 |
| GBP/JPY | 34 | 120,5 | 145,4 | 2,5 |
| EUR/JPY | 23 | 125 | 146,2 | 2,0 |
| USD/JPY | 16 | 97 | 139,0 | 1,2 |

El reloj y el símbolo están asociados. EUR/USD como grupo de baja demora difiere también en precio, volatilidad y coste. La diferencia no identifica causalmente el efecto de acelerar el procesamiento. En 52 de 53 fallos se registró fin por broker. No usar ese estado como prueba de entrada. En 25 de 147 cerradas hubo huecos o una cola de más de 60 segundos sin lectura. En fases se documentaron 128 con verde y 94 con un tramo de 60 segundos. Un muestreo por minuto omitió 15 de los 128 verdes observados. Ninguno de los 176 veredictos de IA quedó guardado al disparo. En 94 de 95 posiciones cerradas con IA se guardó después de solicitar la apertura.

A coste cero, uno, dos o mediana de cada par resultan respectivamente 160, 122, 65 y 100 oportunas sobre las 254 únicas. Con ancla de hasta 0,2 pips quedan 221 clasificables y 114 oportunas al coste de un pip. [Tabla completa](sensibilidad.csv). En 106 ventanas comparables de Capital.com, bajo precio medio menos un pip se obtienen 52 persistencias frente a 40 usando bid y ask. El acuerdo individual de Twelve Data con bid y ask es 78/106. Al exigir además diferencia de precio medio de hasta un pip, 45/63 coinciden. La caché es una submuestra de noviembre. No se extrapola a diciembre.

## Contrastes de esperas

[Resultados por periodo](confirmaciones.csv). Los 239 episodios únicos observables se siguen incluso si el contrato hubiera terminado. Dos cierres positivos en diez minutos de exposición constituyen el criterio de esta tabla. No se exige la holgura adicional usada en la etiqueta Oportuna. «Fuera» cuenta aciertos originales excluidos. No se considera pérdida económica abstenerse.

| Condición en diez minutos | Aceptados | Éxitos al disparo entre aceptados | Éxitos al esperar | Perdidos entre aceptados | Nuevos | Fuera | P90 adverso antes y después en pips |
|---|---:|---:|---:|---:|---:|---:|---:|
| Esperar 2 min | 239 | 127 | 121 | 42 | 36 | 0 | 8,59 / 8,31 |
| Dos cierres de EMA | 202 | 127 | 92 | 44 | 9 | 0 | 7,19 / 8,96 |
| Caja y EMA tras ruptura | 115 | 70 | 54 | 22 | 6 | 57 | 8,67 / 9,81 |
| Solo llegada desde fuera al disparo | 10 | 8 | 5 | 3 | 0 | 119 | 6,04 / 10,26 |

El último control se añadió para evitar confundir estar ya dentro de la caja con volver a ella. En los 254 episodios se identifican 235 cajas, 136 con ruptura, 119 con condición amplia observada y 62 con toque posterior del borde en la ventana observada. La enorme frecuencia de cajas cuestiona su selectividad. Solo diez reingresos estrictos son analizables. En uno de ellos se dispone de prueba temporal de diciembre ajena a las fechas manuales. No permite validar ni descartar la técnica discrecional.

A igual reloj final de 30 min, desde el disparo se obtienen 175 éxitos frente a 173 al esperar dos minutos. Con EMA son 134 y con caja 77. [Control por duración](tiempos.csv) posterior al plan. Si se redistribuyen dentro de cada par los tiempos de espera observados entre los mismos aceptados, los recuentos esperados a diez minutos son 112,7 para EMA y 61,6 para caja, frente a los 92 y 54 reales. Se conserva la selección retrospectiva. Esta comparación no establece causalidad.

**Al respetar la disponibilidad** cambia la pregunta. En 16 de 239 ya se había completado el primer par favorable antes o al procesar la alerta. [Control secundario](disponibilidad.csv) desde el primer cierre M1 a partir del procesamiento. Se observan 116 éxitos en diez minutos. Si una confirmación previa permanece válida, usar el máximo entre ese cierre y su instante arroja 97 con EMA y 49 con caja. De 202 aceptadas por EMA, en 161 ambas referencias coinciden. La EMA excluye 8 éxitos y pierde otros 11 entre aceptadas, sin añadir ninguno. La caja excluye 63 y pierde otros 4. Las diferencias por episodio con intervalos descriptivos remuestreando 17 días son -7,95 puntos [-10,61, -5,05] y -28,03 [-33,83, -22,40]. En diciembre apartado la EMA da 11 frente a 13 de 28 y el intervalo toca cero. No se demuestra una demora exacta de entrega ni que la confirmación siguiera activa. Se ha medido la primera ocurrencia observada.

## Qué se podía distinguir antes

La [validación temporal](validacion/RESULTADO.md) compara 188 determinadas de noviembre con 28 de diciembre en cinco días al retirar las fechas elegidas visualmente. El modelo ampliado obtuvo Brier 0,2828 frente a 0,2628 del control y 0,2500 de la tasa constante. Diferencia ampliado menos control +0,0200, intervalo por días [-0,0368, +0,1135]. El signo cambia al retirar un día. No hay mejora robusta.

El espacio a EMA100 M5, la eficiencia de 15 minutos, la distancia firmada a EMA50 M1 y menos cruces previos describen medianas compatibles en ambos periodos. La ruptura cambia de signo. Las oportunas son 32/59 en Asia, 15/28 en Europa y 75/152 en América entre los 239 evaluables. Comparar sin controlar por par, hora, coste y solapamiento confunde calidad y composición. Los indicios son exploratorios. La prueba por tiempo sigue siendo interna y los ejemplos no son observaciones independientes.

**Continuidad.** [LAB-002](../LAB-002/RESULTADO.md) mide demora fija en X4 con costes por par. [LAB-004](../LAB-004/RESULTADO.md) separa actividad y dirección en tres pares. [LAB-005](../LAB-005/RESULTADO.md) recupera el universo anterior al disparo. Se comparten precios y tiempos cuando procede. Las mismas fechas no generan réplicas independientes por cambiar de ficha.
