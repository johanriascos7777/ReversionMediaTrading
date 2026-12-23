# Laboratorio de reversión a la media

[Inicio](../README.md) · [Plan de investigación](../estudios/LAB-006/TABLERO.md) · [Hipótesis](HIPOTESIS.md) · [Decisiones](DECISIONES.md) · [Biblioteca](../biblioteca/README.md)

**Pregunta central** — Al aparecer Cascada, ¿qué información disponible en ese instante permite distinguir un giro aprovechable de un primer intento que todavía va a sufrir una extensión adversa?

Para retomar una investigación, lee la [misión](../../README.md#-misión-y-visión), busca el antecedente aquí y abre la última ficha relacionada. Verifica el commit y el corte antes de reutilizar cifras. En demo importan el primer verde, la holgura previa, la duración, el mejor momento y los casos sin verde observado. En real también cuenta el neto.

## Estado al 22 de diciembre de 2026 UTC

| ID | Pregunta y evidencia | Dictamen y siguiente paso |
|---|---|---|
| [LAB-001](../estudios/LAB-001/RESULTADO.md) | ¿Qué permite concluir la historia v3? [Consultas](../estudios/LAB-001/LAB-001.sql) y [datos](../estudios/LAB-001/datos.csv) | Auditoría descriptiva. Reconstruir por separado señal, disponibilidad y posición. Revisar el significado del marcador antes de usarlo. |
| [LAB-002](../estudios/LAB-002/DISENO.md) | ¿Cuánta oportunidad se consume entre el cruce y el momento de poder actuar? | [Réplica en 6.578 eventos](../estudios/LAB-002/RESULTADO.md). Diferenciar plazo fijo de igual duración. La sensibilidad a huecos impide recomendar esperar. |
| [LAB-003](../estudios/LAB-003/RESULTADO.md) | Calidad de la alerta, ejecución, oportunidad y [validación temporal](../estudios/LAB-003/validacion/RESULTADO.md) | [Seguimiento hasta A297](../estudios/LAB-003/SEGUIMIENTO.md). 263 filas, 249 clasificables. Ninguna confirmación adicional validada. |
| [LAB-004](../estudios/LAB-004/RESULTADO.md) | ¿Más dirección o solo más movimiento? | Nueve familias y control opuesto. Autocorrelación inestable en el tramo registrado. |
| [LAB-005](../estudios/LAB-005/RESULTADO.md) | ¿Qué ocurre en los desequilibrios que nunca alertan? | 7.659 comparaciones con control. El indicio pierde fuerza al excluir EUR/GBP. |
| [LAB-006](../estudios/LAB-006/PLAN.md) | Réplica prospectiva | Propuesta sin ejecutar. Sellar margen útil y duración antes de observar otra muestra. |
| [LAB-007](../estudios/LAB-007/RESULTADO.md) | ¿Qué ocurre cuando el primer verde tarda más de tres horas? [Plan](../estudios/LAB-007/PLAN.md) y [ampliación](../estudios/LAB-007/AMPLIACION.md) | En 17 de 240 se observó el plazo sin verde. La holgura a diez minutos separa esperas a treinta, con poca precisión al plazo. Replicar en semanas nuevas. |
| [LAB-008](../estudios/LAB-008/RESULTADO.md) | ¿El rebote cubre el spread y qué ajustó Capital durante la noche? [Plan](../estudios/LAB-008/PLAN.md) y [réplica](../estudios/LAB-008/REPLICA.md) | En 330 señales registradas y 1.421 simuladas el coste relativo separa la oportunidad temprana. Sin filtro de agotamiento validado. |
| [LAB-009](../estudios/LAB-009/RESULTADO.md) | ¿Llegó el precio a la EMA100 M5 o se acercó la media? [Plan](../estudios/LAB-009/PLAN.md) y [ampliación](../estudios/LAB-009/AMPLIACION.md) | En 333 señales hubo 192 toques y 153 llegadas al nivel original. Distancia y actividad horaria ayudan a estimar el alcance. Sigue abierta la dirección del primer movimiento. |

**Última exploración.** [LAB-009](../estudios/LAB-009/RESULTADO.md) reconstruye las [siete no aprobadas](../informes/EMA100-320.html). Tres tocaron la media en plazo, dos sostuvieron dos cierres. Fuera de estas fichas, la combinación exploratoria de distancia y hora habría conservado 54 toques y eliminado otros 54. El [control de niveles simétricos](../estudios/LAB-009/simetria.csv) no demuestra que el lado de la alerta llegue primero.

**Antecedente de ejecución.** [LAB-008](../estudios/LAB-008/RESULTADO.md) contrasta el bid y el ask de Capital con las proyecciones de LAB-007. Se reconciliaron 240 cierres y 36 ajustes de demo. El [visor privado de Capital](../informes/Capital-y-giros-320.html) separa fases, precios después del cierre, contrafactual de un pip y financiación. La réplica termina antes de la tabla. Las dos muestras se mantienen separadas.

**Antecedente de giros tardíos.** [LAB-007](../estudios/LAB-007/RESULTADO.md) examinó las aperturas de Capital demo hasta A400. El [visor privado de 36 recorridos](../informes/Giros-tardios-320.html) incluye las 32 sin fase verde y las cuatro marcadas que sí la tuvieron. Los retornos tras el cierre son estimaciones de mercado. Las fechas exploradas hasta A400 quedan fuera de cualquier futura reserva ciega.

**Antecedente LAB-003.** El estudio inicial termina en A289. Se completó esa alerta en una extensión hasta A297, sin reajustar los experimentos. Abrir el [visor local de 263 auditorías](../datos-privados/LAB-003/ext297/Auditorias-Cascada.html), el [CSV consolidado](../datos-privados/LAB-003/ext297/episodios.csv), el [informe ejecutivo](../informes/Auditoria-Cascada-v3-LAB-003.pdf) o el [método y diccionario](../estudios/LAB-003/METODO.md). Los dos primeros enlaces requieren la carpeta privada, excluida de Git. No confundir P194 y P197 de diciembre con los identificadores de alerta de noviembre. La ausencia de precio ejecutable y los huecos de seguimiento se mantienen como limitaciones.

**Reparto del trabajo.** Auditoría de datos reconcilió registros, relojes, fuentes, duplicados y huellas. Forense reconstruyó sesiones y fases. Ingeniería reprodujo X4 y comprobó los cierres por un segundo método. Investigación cuantitativa amplió el denominador antes del disparo y ensayó el control de sentido opuesto. Validación fijó su diseño antes de recibir las etiquetas de mercado, verificó predicciones y objetó el escaso alcance temporal. Las cinco perspectivas comparten insumos. La revisión es interna, sin muestra externa ciega.

### Qué ya se intentó

El [estudio original](../../docs/research/cascada-3tf/RESULTADO.md) conserva cifras, criterios y scripts. Las conclusiones se limitan a esas muestras y contratos. Buscar también en [observaciones](../../docs/refactor/OBSERVACIONES.md), [decisiones](../../docs/refactor/DECISIONES.md) y [pendientes](../../docs/refactor/PENDIENTES.md) por par, fecha o ID.

| Antecedente | Evidencia histórica | Qué justificaría reabrirlo |
|---|---|---|
| C3-01 · Cruce y filtros | El cruce no mostró superioridad consistente sobre controles de distancia. En sesión, pendiente e intento tampoco se sostuvo la mejora. | Pregunta distinta, p. ej. duración de verde a igual distancia y volatilidad. |
| C3-02 · Contrato X4 | Menor cola adversa y menor duración que X0 bajo sus reglas. Cambió la muestra de entradas. Los proxies de noticias no pasaron. | Comparación emparejada por episodio y, aparte, políticas completas. |
| C3-03 · Triángulo | El filtro no pasó. El subgrupo de tres estirados se eligió después. | Datos posteriores al descubrimiento, sin reutilizar los que generaron la idea. |
| C3-04 · Objetivo y tamaño | Mínimo de objetivo y piso de tamaño no cumplieron el criterio completo. | Cambio material de costes o contrato con criterio nuevo. |
| C3-05 · Fuerza de divisa | En el 89,5 % la divisa ya había girado. Esperarla cambió poco. La entrada parcial fue inestable. | Una señal observable de segundo impulso con predicción distinta. |
| C3-06 · Persecución | La pendiente no anticipó de forma estable la extensión. El control simple redujo más la cola. | Demostrar información adicional sobre distancia y velocidad. |
| C3-07 · Freno de 1 ATR | En 2025 redujo extremos pero falló el criterio de neto. Esos datos ya fueron vistos. | Objetivo de investigación diferente y muestra reservada. |
| OBS-25N · Retesteo | Una venta manual descrita el 25 de noviembre. Horas y vínculo por reconciliar. | Nivel definido antes de la ruptura y comparación con una espera de igual duración, incluyendo los casos sin retesteo. |

## Organización y desacuerdos

Las Skills son modos de trabajo que se pueden invocar por separado. No instalan procesos ni generan revisiones independientes por sí mismas. La sesión que coordina mantiene una sola ficha y pide la especialidad necesaria para resolver la duda actual.

| Especialidad local | Entrega compartida | Pregunta crítica |
|---|---|---|
| [Auditoría de datos](../../.agents/skills/rmt-data-audit/SKILL.md) | Cohorte, linaje, relojes y exclusiones | ¿Podríamos estar midiendo una interrupción o un rechazo? |
| [Forense de señales](../../.agents/skills/rmt-signal-forensics/SKILL.md) | Cronología, contraejemplo y observación del trader | ¿Qué se podía ver antes del desenlace? |
| [Investigación cuantitativa](../../.agents/skills/rmt-quant-research/SKILL.md) | Mecanismo, explicación rival y diseño fechado | ¿Aporta más que esperar o estar a igual distancia? |
| [Ingeniería de reproducción](../../.agents/skills/rmt-replay-engineering/SKILL.md) | Simulación aislada, versiones, prueba mínima y discrepancias | ¿Se simularon exactamente los mismos eventos y costes? |
| [Validación estadística](../../.agents/skills/rmt-statistical-validation/SKILL.md) | Recuento independiente cuando sea posible, incertidumbre y dictamen | ¿Qué resultado haría cambiar la conclusión? |

1. **Abrir.** Copiar [memoria/FICHA.md](FICHA.md) al siguiente ID libre `LAB-NNN.md`, enlazarlo aquí y registrar el antecedente. El trader aporta el criterio de utilidad. Los umbrales propuestos por IA permanecen identificados como propuestas.
2. **Diseñar.** Auditoría delimita la muestra. Forense contrasta episodios con el futuro oculto. Investigación traduce una observación en una prueba. Validación objeta el diseño antes de mirar la reserva. Conservar una versión fechada del plan y su huella antes de ejecutar una prueba confirmatoria.
3. **Reproducir.** Ingeniería conserva comando, revisión, semilla, huellas y conteos por etapa. Separar hallazgos de fallos de datos y de ejecución. Si cambia el código o la muestra, conservar la corrida anterior y explicar el cambio.
4. **Resolver.** Validación recalcula al menos el contraste primario y expone la mejor explicación rival. Si hay desacuerdo, registrar las dos interpretaciones y la prueba que las separaría. Si falta esa prueba, dictamen inconcluso. Identificar la revisión interna como tal. Una revisión ciega recibe el plan y los datos necesarios antes de ver la interpretación del autor.
5. **Cerrar o retomar.** Registrar fecha, decisión, motivo y próxima comprobación aquí y en la ficha, incluso si el intento falló. Una hipótesis revisada enlaza la anterior con otro ID. No sobreescribir el criterio original. Versionar texto, consultas y agregados reproducibles. Mantener fuera de Git secretos, datos individuales, capturas privadas y volcados.

Un resultado favorable abre una propuesta. Se mantiene la exigencia del proyecto de validar cambios de indicadores en un entorno experimental aislado antes de producción. La ausencia de la ruta histórica `/experimental` queda documentada en LAB-001. Estas investigaciones no habilitan cambios de estrategia, arranques de servicios ni operaciones.

## Criterios metodológicos

Separar desarrollo y evaluación por tiempo, con el pasado disponible en cada fecha, sigue la [validación temporal con origen móvil de Hyndman y Athanasopoulos](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation). Registrar todas las variantes probadas permite juzgar el efecto de escoger entre muchas hipótesis, un problema estudiado en finanzas por [Harvey, Liu y Zhu](https://www.nber.org/papers/w20592). Sus umbrales no se trasladan automáticamente a esta estrategia.
