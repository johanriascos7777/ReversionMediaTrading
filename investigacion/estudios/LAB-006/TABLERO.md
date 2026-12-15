# LAB-006 · Cascada v3 con ChatGPT

[Tablero de investigación](https://johanriascos7777.atlassian.net/jira/software/projects/CHATGPT/boards/72) · [Guía del proyecto](https://johanriascos7777.atlassian.net/browse/CHATGPT-1) · [Memoria del laboratorio](../../README.md) · [Réplica propuesta](PLAN.md)

**15 de diciembre de 2026 · Registro inicial de planificación.** El titular dirige y decide. ChatGPT es su asistente de investigación. El proyecto de Jira tiene la clave `CHATGPT` y el tablero 72 solo muestra tareas de ese proyecto. Las nueve tareas se crearon pendientes. La guía es la épica que las agrupa. Jira conserva el estado de trabajo y las fichas locales conservan la evidencia.

> ¿Qué información observable permite distinguir una sobreextensión que todavía tiene capacidad de continuar de otra que está agotándose y próxima a desarrollar una reversión aprovechable?

## Orden de trabajo

Las seis líneas de la propuesta original conservan sus letras. Los puntos 02, 03 y 09 separan las labores de control, preparación prospectiva y decisión. Las dependencias indican qué debe estar resuelto para cerrar cada paso. La bitácora se actualiza desde el principio.

| Paso | Ficha en Jira | Requiere |
|---|---|---|
| 01 | [LAB-006A · Revisión adversarial de las conclusiones de Cascada v3](https://johanriascos7777.atlassian.net/browse/CHATGPT-2) | Puede empezar |
| 02 | [Datos y relojes · Separar la calidad de la señal y la ejecución](https://johanriascos7777.atlassian.net/browse/CHATGPT-3) | Puede empezar |
| 03 | [Reserva prospectiva · Fijar muestra, efecto útil y reglas de parada](https://johanriascos7777.atlassian.net/browse/CHATGPT-4) | 01, 02 |
| 04 | [LAB-006B · Dinámica del agotamiento antes del giro](https://johanriascos7777.atlassian.net/browse/CHATGPT-5) | 03 |
| 05 | [LAB-006C · Madurez de la reversión y persistencia del rebote](https://johanriascos7777.atlassian.net/browse/CHATGPT-6) | 03 |
| 06 | [LAB-006D · Regímenes de mercado y estabilidad entre pares](https://johanriascos7777.atlassian.net/browse/CHATGPT-7) | 04, 05 |
| 07 | [LAB-006E · Coste de confirmación y recorrido sacrificado](https://johanriascos7777.atlassian.net/browse/CHATGPT-8) | 06 |
| 08 | [LAB-006F · Validación prospectiva en semanas nuevas](https://johanriascos7777.atlassian.net/browse/CHATGPT-9) | 03, 07 |
| 09 | [Dictamen y memoria · Qué aprendimos y qué podría cambiar la decisión](https://johanriascos7777.atlassian.net/browse/CHATGPT-10) | 08 |

**Primera acción.** Abrir una copia de [memoria/FICHA.md](../../memoria/FICHA.md) para 006A y listar las afirmaciones de [LAB-001 a LAB-005](../../memoria/INDEX.md). Para cada una, fijar la objeción que más podría cambiarla antes de recalcularla. En paralelo, comprobar los relojes del punto 02 con los cortes ya estudiados. El análisis inicial de 255 filas y el [seguimiento hasta A297](../LAB-003/SEGUIMIENTO.md) se solapan.

**Reserva sin abrir.** Aún falta acordar el mínimo efecto útil, el coste de perder una oportunidad, el límite de excursión adversa y la duración de la prueba. Identificar semanas completas sin consultar y documentar cualquier exposición accidental. Un número de alerta posterior a A297 por sí solo no garantiza independencia. El contraste original de [LAB-006](PLAN.md) sigue siendo el saldo pareado de EUR/GBP a 60 minutos con las reglas de [LAB-005](../LAB-005/PLAN.md).

## Banco de hipótesis

Consultar [las siete hipótesis, sus antecedentes y las pruebas pendientes](../../memoria/HIPOTESIS.md). Cada revisión conserva el dictamen inicial y la fecha de la nueva evidencia.

## Responsabilidades

- Auditoría de datos verifica procedencia, cortes, relojes y ausencias. Forense revisa la trayectoria en dos pasos con el futuro oculto durante el primero.
- Investigación cuantitativa declara un mecanismo, una explicación rival y la prueba que los separa. Ingeniería de reproducción compara alternativas sobre los mismos episodios en un entorno aislado.
- Validación estadística objeta el diseño antes de conocer el resultado, recalcula el contraste principal y registra desacuerdos. Las cinco funciones comparten fuentes. Esa revisión es interna.

## Qué debe quedar documentado

1. Conservar la memoria de LAB-001 a LAB-005 con su corte original y el diseño de LAB-006.
2. Verificar permisos, privacidad y límites del servicio antes de compartir cualquier material. Mantener las fuentes individuales en almacenamiento privado.
3. Usar el repositorio para métodos y resultados reproducibles, el archivo privado para registros por evento y este Jira para coordinar avances. Una wiki sería opcional.
4. Organizar la lectura por resumen, misión, estrategia, estudios, hipótesis, auditorías, estadísticas, bibliografía, especialistas y decisiones. Un único origen por resultado.
5. Abrir una ficha por estudio con diseño, muestra, comparación, resultado, incertidumbre, objeción, dictamen y próxima prueba.
6. Versionar las hipótesis. Conservar las descartadas, el motivo y la condición bajo la cual merecerían reabrirse.
7. Mantener en Jira el objetivo, dependencia, criterio de cierre, estado real y evidencia de cada tarea. La selección para trabajar indica preparación de investigación.
8. Registrar al inicio el diseño, en cada ejecución los recuentos e incidencias y al cierre la decisión revisada. Dejar escrita la próxima acción para otra sesión.
9. Versionar la documentación tras revisar datos sensibles y obtener autorización para publicar. Toda propuesta futura de cambio en la aplicación requerirá aprobación expresa y una rama separada de main.

## Fichas de trabajo al crear el tablero

Esta copia permite retomar el plan sin acceso a Jira. Los resultados de la fase nueva se registrarán en fichas fechadas, enlazadas al [índice de investigaciones](../../memoria/INDEX.md). Las cifras siguientes proceden de los estudios anteriores. No se han realizado operaciones ni se ha aprobado ningún cambio en la aplicación.

### [01 · LAB-006A · Revisión adversarial de las conclusiones de Cascada v3](https://johanriascos7777.atlassian.net/browse/CHATGPT-2)

**¿Qué conclusiones siguen en pie si cambiamos el coste, el horizonte o la forma de contar las señales?**

**Prioridad** · Crítica

**Responsable de la revisión** · Validación estadística con Auditoría de datos e Ingeniería de reproducción

Primer trabajo del tablero. Usar solo las versiones históricas ya examinadas. Redactar para cada afirmación la objeción que más podría cambiarla antes de recalcularla.

**Antecedentes.** En LAB-003, entre 254 episodios únicos del corte inicial, cambiar el coste supuesto de cero a uno y a dos pips redujo las oportunas de 160 a 122 y a 65. En la prueba de 28 casos de diciembre el Brier del modelo ampliado fue 0,2828 frente a 0,2628 del control. Un día puede cambiar el signo de la diferencia.

- Separar cohortes, definiciones, fechas y unidades de LAB-001 a LAB-005. Reconstruir primero los denominadores originales. Distinguir simulaciones X4, desequilibrios, alertas únicas y posiciones.
- Repetir el cálculo principal por una segunda vía. Variar solo un supuesto por vez entre costes, precio de referencia, horizonte, ancla, huecos, duplicados y ventanas solapadas. Documentar las variantes añadidas después.
- Comprobar si el ATR explica la etiqueta por construcción, si el resultado depende de un par o una semana y si se conocía cada rasgo al decidir. Contrastar movimiento favorable y opuesto.
- Separar fiabilidad del cálculo, incertidumbre, utilidad y validez externa. Registrar errores de clasificación, intentos fallidos y resultados contrarios.

**Criterio de cierre.** Una fila por afirmación con fuente, versión, denominador, estimación original y recalculada, intervalo, supuesto más influyente y decisión de mantener, acotar, retirar o dejar pendiente. Una discrepancia no explicada impide usar esa afirmación como base confirmatoria.

[memoria/INDEX.md](../../memoria/INDEX.md) · [LAB-002/RESULTADO.md](../LAB-002/RESULTADO.md) · [LAB-003/RESULTADO.md](../LAB-003/RESULTADO.md) · [LAB-003/validacion/RESULTADO.md](../LAB-003/validacion/RESULTADO.md) · [LAB-004/RESULTADO.md](../LAB-004/RESULTADO.md) · [LAB-005/RESULTADO.md](../LAB-005/RESULTADO.md)

### [02 · Datos y relojes · Separar la calidad de la señal y la ejecución](https://johanriascos7777.atlassian.net/browse/CHATGPT-3)

**¿Qué podíamos observar en cada instante y qué parte de la trayectoria podemos reconstruir de forma fiable?**

**Prioridad** · Crítica para la auditoría

**Responsable de la revisión** · Auditoría de datos con Forense de señales

Trabajar junto con 01 sobre los cortes históricos. Definir un contrato de datos para B, C y E sin ampliar la muestra ni abrir la reserva.

**Antecedentes.** Hasta A297 hubo 231 filas con cobertura completa de mercado M1, 29 parciales y 3 con ancla discrepante. De 56 intentos fallidos, 29 tuvieron trayectoria oportuna por precio. En el corte inicial ningún veredicto de IA entre los 176 guardados constaba al disparo.

- Conservar la clave por par, dirección y disparo, más los identificadores distintos de alerta y posición. Separar UTC, hora local y sello de apertura de la vela. Anotar disparo, procesamiento, solicitud, primera muestra, veredicto y huecos. No inferir la hora de ejecución.
- Clasificar cada variable según estuviera disponible al disparo, durante la espera o únicamente después del desenlace. Un dato sin constancia de disponibilidad no entra en la predicción. Evitar velas superiores aún abiertas.
- Verificar procedencia y derechos de uso antes de recuperar datos. Comparar fuente, ancla y frecuencia. Medir por símbolo la demora mediana y el percentil 90, diferencial, sesgo y disponibilidad de compra y venta. No imputar huecos.
- Conciliar abiertas, cerradas, fallidas, bloqueadas y sin vínculo. Separar ausencia de seguimiento, censura y ausencia de verde observado. En el corte inicial, el muestreo por minuto omitió 15 de los 128 verdes del seguimiento.
- Revisar en privado los tres ejemplos manuales de diciembre como control de relojes con desenlace ya visto. Mantener sus fechas fuera de la prueba independiente.

**Criterio de cierre.** Entregar diccionario de disponibilidad, tabla de cobertura y flujo de exclusiones por corte y par. Cada campo ausente debe conservar su motivo. Ninguna apertura fallida se convertirá por defecto en una señal de baja calidad.

[LAB-001/RESULTADO.md](../LAB-001/RESULTADO.md) · [LAB-003/PLAN.md](../LAB-003/PLAN.md) · [LAB-003/METODO.md](../LAB-003/METODO.md) · [LAB-003/ejecucion/INFORME.md](../LAB-003/ejecucion/INFORME.md) · [LAB-003/SEGUIMIENTO.md](../LAB-003/SEGUIMIENTO.md)

### [03 · Reserva prospectiva · Fijar muestra, efecto útil y reglas de parada](https://johanriascos7777.atlassian.net/browse/CHATGPT-4)

**¿Qué resultado sería útil y qué semanas pueden aportar una prueba genuinamente nueva?**

**Prioridad** · Obligatoria antes de explorar B y C

**Responsable de la revisión** · Validación estadística con Investigación cuantitativa y el titular del proyecto

Delimitar la reserva antes de nuevas búsquedas. Mantenerla sin consultar durante B a E. Usar la auditoría de 01 y el contrato de 02 para preparar el diseño. Registrar por separado las preguntas secundarias antes de abrir la reserva.

**Antecedentes.** [El protocolo de LAB-006](PLAN.md) ya propone una réplica prospectiva de EUR/GBP. Las ventanas de 2025 y 2026 ya vistas, incluidas las alertas hasta A297 y los días elegidos visualmente, son de descubrimiento. Un ID mayor por sí solo no prueba independencia.

- Acordar con el titular el margen de mejora mínimo, la pérdida de oportunidades tolerable y el límite del retroceso adverso alto. Explicitar en qué unidades se decide cada criterio y qué incertidumbre es admisible.
- Estimar con bloques semanales históricos cuántas semanas se necesitan. Fijar fechas completas, regla de parada, tratamiento de faltantes y fuentes. Agrupar símbolos que compartan semana y purgar al menos el mayor horizonte a ambos lados de la separación cuando corresponda.
- Conservar el contraste principal de LAB-006 sin cambiar barreras ni controles. Registrar versiones, fecha UTC y huellas. Anotar quién examinó cada periodo. Aislar cualquier periodo consultado accidentalmente.
- Separar el plan primario de las comparaciones secundarias. Definir antes del contraste la familia de pruebas, el ajuste por multiplicidad y el tratamiento de datos insuficientes.

**Criterio de cierre.** Guardar la ficha fechada con el cálculo de tamaño, acuerdos explícitos, límites, reserva y criterio de decisión verificables. Si falta el margen útil o ya se observaron desenlaces, registrar el bloqueo. La creación de esta tarjeta no congela el protocolo.

[LAB-006/PLAN.md](PLAN.md) · [memoria/FICHA.md](../../memoria/FICHA.md) · [LAB-005/PLAN.md](../LAB-005/PLAN.md) · [LAB-005/RESULTADO.md](../LAB-005/RESULTADO.md)

### [04 · LAB-006B · Dinámica del agotamiento antes del giro](https://johanriascos7777.atlassian.net/browse/CHATGPT-5)

**A igual extensión y volatilidad, ¿una pérdida de impulso anticipa menos recorrido adverso o solo un mercado más lento?**

**Prioridad** · Muy alta

**Responsable de la revisión** · Investigación cuantitativa con Ingeniería de reproducción

Tras 01 a 03, trabajar con historia examinada. H-002, H-003 y H-006. Empezar en el desequilibrio, incluyendo oportunidades sin cruce y las que caducaron.

**Antecedentes.** En LAB-005 hubo 1.449 inicios sin cruce compatible en 2025 y 1.902 en 2026 entre las ventanas válidas. Limitar el estudio a alertas emitidas seleccionaría parte del fenómeno. En LAB-004 la actividad podía mejorar los resultados en ambos sentidos.

- Medir a instantes predefinidos velocidad firmada, desaceleración, distancia al último extremo, tiempo entre extremos nuevos, concentración del movimiento y avance por unidad de recorrido. Distinguir expansión del ATR y desplazamiento real del precio.
- Comparar con par, hora, volatilidad, coste, distancia y espacio semejantes. Examinar por separado eficiencia en 15 minutos y cruces en 30 minutos. Controlar cierres repetidos, ritmo de cotización y actividad simultánea de otros pares.
- Usar los mismos cierres en sentido opuesto. Medir extensión adicional, orden de barreras y tiempo hasta otro extremo. Si ambos sentidos mejoran por igual, la evidencia describe actividad y no identifica dirección.
- Conservar la autocorrelación como hipótesis secundaria inestable. Registrar el total de variantes y separar descubrimiento, comparación temporal y prueba prospectiva.

**Criterio de cierre.** Entregar curvas por edad del desequilibrio, magnitudes e incertidumbre semanal, recuentos con y sin cruce y contraejemplos. Conservar como candidata solo una variable disponible al decidir que aporte información sobre el control y resista la explicación rival.

[LAB-004/PLAN.md](../LAB-004/PLAN.md) · [LAB-004/RESULTADO.md](../LAB-004/RESULTADO.md) · [LAB-005/PLAN.md](../LAB-005/PLAN.md) · [LAB-005/RESULTADO.md](../LAB-005/RESULTADO.md) · [LAB-006/PLAN.md](PLAN.md)

### [05 · LAB-006C · Madurez de la reversión y persistencia del rebote](https://johanriascos7777.atlassian.net/browse/CHATGPT-6)

**¿Qué distingue un rebote transitorio de una reversión persistente cuando todavía desconocemos el desenlace?**

**Prioridad** · Muy alta

**Responsable de la revisión** · Forense de señales con Investigación cuantitativa y Validación estadística

Tras 01 a 03, en paralelo con B. Contrastar H-005 y H-007 en episodios históricos. Conservar las observaciones visuales como origen de hipótesis.

**Antecedentes.** En los dos casos de GBP/JPY, el mayor recorrido a largo plazo coexistió con más extensión inicial en la segunda señal. En GBP/USD el primer cruce de EMA100 M1 ya formaba parte del disparo y no hay prueba de cuándo se fijó la zona manual. Los ejemplos sirven para buscar contraejemplos.

- Auditar primero con el futuro oculto y registrar una predicción con hora. Revelar después la trayectoria. Diferenciar observación inicial, evolución, confirmación y deterioro. Estudiar recuperaciones posteriores a un cierre adverso de un ATR sin borrar esos episodios.
- Medir ocho dimensiones por separado. Momento del giro, holgura previa, potencial, persistencia, estabilidad tras el primer verde, eficiencia favorable respecto de la excursión adversa, madurez estimable a tiempo y posibilidad efectiva de actuar.
- Descomponer el acercamiento a la media entre movimiento del precio y deriva de la EMA. Medir retrocesos, segundos intentos, falsas rupturas y relación M1, M5 y M15 solo con cierres conocidos. Comparar con mecanismos sin zonas ni cruces.
- Conservar las cinco clases históricas y la regla de LAB-003. Evaluar además tiempo al primer verde, duración, recaídas, mejor momento y recuperación a 175 minutos si la ventana es continua. No confundir dos cierres positivos con un minuto de verde continuo.
- Contrastar predicción humana fechada, referencia simple y contexto adicional en los mismos casos. Incluir un veredicto de IA solo si ya se podía consultar a la hora evaluada. Registrar abstenciones y su cobertura.

**Criterio de cierre.** Entregar trayectorias comparables, tabla de cambios de clase al variar horizonte y costes, errores de predicción y casos que contradigan la hipótesis. Una asociación visible únicamente tras el desenlace queda como descripción.

[LAB-003/PLAN.md](../LAB-003/PLAN.md) · [LAB-003/RESULTADO.md](../LAB-003/RESULTADO.md) · [LAB-003/validacion/RESULTADO.md](../LAB-003/validacion/RESULTADO.md) · [LAB-006/PLAN.md](PLAN.md)

### [06 · LAB-006D · Regímenes de mercado y estabilidad entre pares](https://johanriascos7777.atlassian.net/browse/CHATGPT-7)

**¿En qué entornos se mantiene el efecto y cuándo lo explica un solo par, fuente o periodo?**

**Prioridad** · Alta

**Responsable de la revisión** · Investigación cuantitativa con Auditoría de datos y Validación estadística

Confrontar los hallazgos de B y C con cambios de entorno antes de seleccionar candidatos para la réplica. H-002, H-003 y H-004. Sin mirar semanas reservadas.

**Antecedentes.** En LAB-005 el exceso agrupado fue +3,41 puntos con intervalo de +0,32 a +6,53. Sin EUR/GBP quedó en +1,33 con intervalo de −2,49 a +5,33. La selección fue exploratoria y cada intervalo anual combinado incluyó cero.

- Definir en desarrollo regímenes por volatilidad relativa al par, persistencia de tendencia, dispersión, sesión, coste en ATR y sincronía entre pares. Conservar los límites en evaluación. No asignar un régimen usando el movimiento futuro.
- Comparar periodos consecutivos y resultados por par. Retirar un instrumento y una semana por vez, informar el agregado con y sin EUR/GBP y separar la evidencia con yen de las simulaciones históricas que lo excluyeron.
- Comprobar si las diferencias cambian con la frecuencia de precios, latencia, proveedor, composición horaria o noticias solo cuando exista un registro disponible en ese instante. Evitar interpretar el efecto del símbolo como efecto de latencia.
- Comparar con un modelo simple temporal y el sentido opuesto. Informar tamaño de cada grupo, contraste directo entre grupos e incertidumbre por bloques semanales compartidos. Registrar todos los cortes inspeccionados.

**Criterio de cierre.** Entregar una matriz de efectos por periodo y par con cobertura y límites de aplicación. Si depende de un grupo seleccionado tras conocer el resultado, acotar la afirmación al grupo observado y exigir otra muestra.

[LAB-004/RESULTADO.md](../LAB-004/RESULTADO.md) · [LAB-005/RESULTADO.md](../LAB-005/RESULTADO.md) · [LAB-006/PLAN.md](PLAN.md)

### [07 · LAB-006E · Coste de confirmación y recorrido sacrificado](https://johanriascos7777.atlassian.net/browse/CHATGPT-8)

**¿La confirmación aporta más información que esperar el mismo tiempo y cuánto recorrido consume?**

**Prioridad** · Alta

**Responsable de la revisión** · Ingeniería de reproducción con Forense de señales y Validación estadística

Reutilizar los controles de LAB-002 y la disponibilidad de LAB-003. Tomar los candidatos de B y C y confrontarlos con D. H-001, H-005 y H-007.

**Antecedentes.** Con igual duración, la espera de dos minutos en LAB-002 perdió 842 éxitos y ganó 789. En 239 episodios únicos de LAB-003, 16 habían completado el par favorable al procesar. Desde el primer cierre tras procesar hubo 116 éxitos en diez minutos, frente a 97 con EMA y 49 con zona y EMA bajo los supuestos de disponibilidad.

- Separar el disparo teórico del primer cierre conocido tras procesar. Distinguir ese cierre de una posible recepción humana o ejecución. Medir el recorrido ya consumido antes de cada referencia.
- Comparar sobre los mismos episodios la referencia actual, demora fija, espera de duración comparable sin usar el futuro y confirmación candidata. Documentar por separado el control descriptivo que redistribuye demoras entre aceptados.
- Usar tanto un plazo final común como igual exposición. Conservar faltantes, abstenciones, aceptadas, éxitos perdidos dentro y fuera, éxitos nuevos, duración favorable, ganancia potencial y percentil 90 adverso. Repetir con costes y precios disponibles.
- Examinar si alcanzan la mejora los episodios completos y los aceptados. Medir el coste de perder oportunidades por cada retroceso evitado. Diez reingresos estrictos históricos son insuficientes para dar por validada una regla visual.

**Criterio de cierre.** Entregar matriz emparejada de ganancias y pérdidas por alternativa, curva de recorrido consumido e intervalos por semana. Si esperar lo mismo explica el efecto o la mejora entre aceptadas exige una pérdida excesiva de cobertura, conservar la referencia.

[LAB-002/DISENO.md](../LAB-002/DISENO.md) · [LAB-002/RESULTADO.md](../LAB-002/RESULTADO.md) · [LAB-003/confirmaciones.csv](../LAB-003/confirmaciones.csv) · [LAB-003/disponibilidad.csv](../LAB-003/disponibilidad.csv) · [LAB-006/PLAN.md](PLAN.md)

### [08 · LAB-006F · Validación prospectiva en semanas nuevas](https://johanriascos7777.atlassian.net/browse/CHATGPT-9)

**¿Sobrevive el indicio de EUR/GBP en semanas que nadie haya usado para descubrirlo?**

**Prioridad** · Obligatoria antes de concluir

**Responsable de la revisión** · Validación estadística con una reproducción separada de Ingeniería

Requiere el protocolo de 03, las comprobaciones de A a E y el cierre de las hipótesis secundarias antes de abrir la reserva. El análisis principal sigue siendo el recogido en [el protocolo de LAB-006](PLAN.md). No examinar resultados intermedios para decidir cuándo detenerse.

**Antecedentes.** EUR/GBP se eligió tras ver LAB-005. El efecto agrupado es exploratorio. La réplica evalúa el desequilibrio al inicio, una pregunta distinta de la utilidad de confirmar más tarde.

- Repetir los inicios, separación, precalentamiento, ventanas continuas y emparejamiento de LAB-005. Seleccionar el control de igual símbolo, semana, hora UTC y dirección con ATR más próximo, sin usar su desenlace.
- Medir en EUR/GBP la diferencia pareada de saldo a 60 minutos. Asignar +1 si el avance de un ATR inicial llega primero por cierre, −1 si llega la extensión y 0 si no se toca ninguna barrera. Conservar la definición sin costes para este contraste de dirección.
- Agrupar por semana compartida. Publicar por separado otros pares, el grupo sin yen, la sensibilidad a costes y los controles. En la familia secundaria incluir Brier de oportunidad a diez minutos y el sentido opuesto. Registrar todas las pruebas y ajustar por Holm.
- Recalcular el resultado primario de forma independiente dentro del laboratorio. Informar semanas, tamaño, controles reutilizados, ventanas ausentes, desviaciones y cobertura. Conservar tanto el resultado inicial como el corregido si apareciera un error.

**Criterio de cierre.** Solo se considera validada una ventaja útil si el límite inferior supera el margen acordado, se alcanza la precisión prevista y la revisión no detecta contaminación. Si faltan semanas o garantías, emitir un dictamen inconcluso o inválido según el motivo. Este resultado no autoriza cambios.

[LAB-006/PLAN.md](PLAN.md) · [LAB-005/PLAN.md](../LAB-005/PLAN.md) · [LAB-005/RESULTADO.md](../LAB-005/RESULTADO.md) · [memoria/FICHA.md](../../memoria/FICHA.md)

### [09 · Dictamen y memoria · Qué aprendimos y qué podría cambiar la decisión](https://johanriascos7777.atlassian.net/browse/CHATGPT-10)

**¿Qué aprendimos sobre detección, madurez y coste de actuar, y qué evidencia cambiaría nuestra decisión?**

**Prioridad** · Cierre obligatorio

**Responsable de la revisión** · ChatGPT prepara la síntesis de los cinco especialistas. El titular revisa y decide

Mantener la bitácora desde el primer día. Resolver al terminar la revisión de 01 a 08 o documentar el impedimento concreto. Distinguir siempre exploración, réplica, evidencia insuficiente y fallo de datos.

**Antecedentes.** El punto de partida es conservar Cascada v3 sin cambios. Las cinco categorías resumen trayectorias a un coste y un plazo dados. Una mejora de la etiqueta puede coexistir con menos oportunidades aprovechables.

- Actualizar cada ficha y el índice con fecha UTC, versión, corte, comando reproducible, huellas, efecto, intervalo, denominador, faltantes, objeción más fuerte y condición para reabrir. Preservar variantes fallidas, resultados negativos y desacuerdos.
- Relacionar cada hipótesis H-001 a H-007 y las nuevas con su fuente, contraste, resultado y alcance. Distinguir bibliografía que motivó una prueba de la evidencia medida en Cascada.
- Preparar un informe ejecutivo local con gráficos reales de cobertura, recorridos, estabilidad por semana, efecto e incertidumbre y oportunidades ganadas y perdidas. Conservar el detalle por episodio y el consolidado en almacenamiento privado.
- Explicar qué podía conocerse al disparar, durante la espera y solo al final. Distinguir coste estadístico de esperar y calidad de la ejecución. Registrar por separado el veredicto del titular y la recomendación del asistente.

**Criterio de cierre.** Entregar síntesis revisada, enlaces a evidencias, decisión, limitaciones y siguiente prueba. Solo una ventaja útil y replicada justificaría presentar una propuesta técnica con riesgos y consecuencias. Su implementación requeriría autorización expresa fuera de este estudio.

[README.md](../../README.md) · [memoria/INDEX.md](../../memoria/INDEX.md) · [memoria/FICHA.md](../../memoria/FICHA.md) · [LAB-006/PLAN.md](PLAN.md) · [LAB-006/TABLERO.md](TABLERO.md)
