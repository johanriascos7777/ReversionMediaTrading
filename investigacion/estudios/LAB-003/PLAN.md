# LAB-003 · Madurez de las alertas registradas

Diseño exploratorio fijado el 14 de diciembre de 2026 antes de calcular los contrastes de la cohorte. Las capturas de las posiciones 194, 196 y 197, sus fases y los agregados de LAB-001 ya se conocen. No son una prueba ciega. La inclusión depende de la versión y el ID, nunca del resultado de ejecución. Corte sellado en la alerta 289. No consultar desenlaces de mercado posteriores al corte de observación 06:02 UTC del 14 de diciembre. La última alerta queda censurada.

## Medición

Unidad descriptiva por ID. Para inferencia tomar el primer ID de cada clave par, dirección y t0. Sin duplicar #194 y #195 como sucesos independientes. Separar datos de 12 a 30 de noviembre de los de diciembre. En pruebas de diciembre apartar también los días UTC 10 y 11, elegidos al mirar las capturas. Purgar episodios que crucen fronteras. Comprobar sensibilidad al solapamiento por par. Comprobar en días UTC completos conservando simultaneidad y señalar la escasez de semanas. No hay una reserva prospectiva intacta.

En Twelve Data cada sello M1 abre una vela. Su cierre es conocido como muy pronto al minuto siguiente. Comparar contra el precio que guardó Cascada en t0. Exigir discrepancia absoluta máxima de un pip para una reconstrucción aproximada, publicar sensibilidad a 0,2 pips. No imputar minutos faltantes. Evaluar hasta 30 minutos y por separado hasta 175 minutos exactos de reloj, sin cruzar la pausa semanal. Tomar un pip total como coste de referencia universal de laboratorio, no como spread observado. Sensibilidad a 0, 2 y al diferencial mediano de cada par entre las posiciones demo, solo descriptiva.

Medir avance desde el precio de la señal en el sentido BUY o SELL, por cierres, menos el coste una vez. Definir persistencia como dos cierres consecutivos positivos. No equivale a un minuto continuo. Resultado primario de oportunidad a diez minutos. Usar holgura adversa por cierres antes del primer par positivo y registrar además extremos OHLC por separado. No estimar un orden intrabar. Umbrales exploratorios de investigación, nunca reglas operativas.

Clasificar sobre la trayectoria de mercado, sin emplear el resultado del broker.

- Indeterminada si faltan 30 cierres sucesivos o el ancla del proveedor no es fiable.
- Oportuna si hay persistencia hasta el minuto 10 inclusive y el retroceso neto por cierres anterior al par no supera un ATR14 de M5 de la alerta.
- Prematura si se observa persistencia hasta 30 pero no cumple ambos criterios anteriores.
- Tardía si no hay persistencia a 30 y el avance desde el cierre más adverso de los 10 minutos previos a t0 ya igualaba o superaba el espacio restante a EMA100 M5 en t0. Es un indicio retrospectivo de recorrido consumido. Si faltan los cierres previos, indeterminada.
- Baja calidad si no hay persistencia a 30 y no se cumple el indicio anterior. Comprobar recuperaciones posteriores a 175.

## Contrastes

Antes de t0 usar solo historia disponible hasta el cierre incluido. Comparar estirón, espacio, volatilidad, pendiente, edad del extremo, tendencia, eficiencia de precio, cola de la vela, cruces previos, recorrido consumido, sesión y estructura. Comparar la capacidad predictiva al pasar a diciembre de un control simple de coste relativo, hora y distancia y un modelo ampliado congelado, si hay soporte. Toda búsqueda de rasgos es exploratoria. Hipótesis rival principal, el coste de un pip pesa más contra rangos estrechos.

Reconstruir la caja con máximos y mínimos de 24 velas M5 completas anteriores al último tramo de 60 minutos antes de t0. Predefinir consolidación con anchura entre 2 y 8 ATR de M5 y eficiencia direccional de la caja inferior a 0,5. Separar ruptura por cierre exterior, reingreso por cierre interior y retesteo del borde desde dentro. El nivel naranja manual de GBP/USD se contrasta aparte y nunca se usa para elegir cajas. Una recuperación futura solo puede evaluar una decisión posterior.

Para cada episodio comparar el cruce actual con (a) espera fija de 2 min, (b) dos cierres M1 consecutivos del lado recuperado de la EMA100 tras t0 contando el disparo como primero si procede, (c) reingreso a caja tras ruptura con EMA recuperada. Espera máxima 10 min. Evaluar el avance tras la nueva referencia en el mismo episodio, a reloj común de 30 y con diez minutos de exposición por alternativa. Contar las oportunidades sin confirmación y las ya consumidas. Comparar la regla dinámica también con esperas fijas sobre los mismos casos. No atribuir el efecto de seleccionar casos al cambio de instante. LAB-002 conserva su propio contrato X4 y su muestra histórica fuera de esta cohorte.

El valor práctico de cualquier mejora debe incluir cobertura, holgura y cola, además de persistencia. Sin señal estable fuera del tramo de desarrollo no se propone adoptar un filtro. El registro y las fases privadas permanecen fuera de Git.
