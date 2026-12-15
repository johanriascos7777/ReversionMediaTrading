# Laboratorio de reversión a la media

**Para retomar el trabajo** · [Plan de nueve puntos](estudios/LAB-006/TABLERO.md) · [Hipótesis](memoria/HIPOTESIS.md) · [Decisiones](memoria/DECISIONES.md)

**Para revisar la evidencia** · [Índice de investigaciones](memoria/INDEX.md) · [Ficha de estudio](memoria/FICHA.md) · [Método y diccionario de datos](estudios/LAB-003/METODO.md) · [Biblioteca](biblioteca/README.md)

**Pregunta de la fase actual.** ¿Qué observación, disponible cuando se puede actuar, ayuda a distinguir una reversión persistente de un rebote que todavía sufrirá otra extensión adversa?

**Decisión vigente.** Mantener Cascada v3 sin cambios. Estudiar la madurez de las señales y el coste de la espera. La revisión de resultados no autoriza cambios de la aplicación ni operaciones.

**Próximo paso.** LAB-006A revisará las conclusiones del histórico. Antes de consultar semanas nuevas hay que acordar la magnitud útil y el plazo de la [réplica](estudios/LAB-006/PLAN.md).

## Dónde están los resultados

| Pregunta | Qué se observó | Qué impide concluir más |
|---|---|---|
| [LAB-001 · ¿Qué mide el registro?](estudios/LAB-001/RESULTADO.md) | El disparo, la solicitud y el seguimiento usan relojes distintos. | La solicitud no acredita el momento exacto de ejecución. |
| [LAB-002 · ¿Conviene esperar dos minutos?](estudios/LAB-002/RESULTADO.md) | En 6.578 eventos simulados, el cambio en persistencia fue de -5,85 puntos con un plazo común y -0,81 con igual duración. | A igual duración el intervalo semanal incluye cero. |
| [LAB-003 · ¿Qué calidad tienen las señales?](estudios/LAB-003/SEGUIMIENTO.md) | El seguimiento hasta A297 reunió 263 registros y 262 episodios únicos. Se clasificaron 249 registros a 30 minutos. | Los costes y el plazo cambian la clasificación. Los [contrastes iniciales](estudios/LAB-003/RESULTADO.md) conservan su propio corte de 255 registros. |
| [LAB-004 · ¿Movimiento o dirección?](estudios/LAB-004/RESULTADO.md) | La autocorrelación destacó en un periodo y cambió de signo en las alertas posteriores. | Solo hubo cuatro semanas en el contraste registrado de los tres pares. |
| [LAB-005 · ¿Qué ocurre antes del cruce?](estudios/LAB-005/RESULTADO.md) | En 7.659 comparaciones, el exceso de saldo direccional agrupado fue de 3,41 puntos. | La agrupación fue posterior al análisis anual. Sin EUR/GBP el intervalo incluye cero. |

Los resultados históricos comparten observaciones. Sus tamaños de muestra no se suman.

## Archivo local

| Qué consultar | Dónde encontrarlo |
|---|---|
| Auditorías de las alertas | [Visor interactivo](datos-privados/LAB-003/ext297/Auditorias-Cascada.html) · [Consolidado por alerta](datos-privados/LAB-003/ext297/episodios.csv) |
| Casos de diciembre | [Trayectorias](datos-privados/LAB-003/expedientes/RESULTADO.md) · [Ejecución](datos-privados/LAB-003/expedientes/EJECUCION.md) · [Ampliación](datos-privados/LAB-003/expedientes/SEGUIMIENTO.md) |
| PDF anteriores | [Diagnóstico estratégico](informes/Diagnostico-estrategico-ReversionMediaTrading.pdf) · [Auditoría de Cascada v3](informes/Auditoria-Cascada-v3-LAB-003.pdf) |

Estos enlaces requieren los archivos del equipo original. Git excluye `datos-privados/` e `informes/`. Antes de trasladar el laboratorio a otro equipo, conservar una copia privada de ambas carpetas. Los estudios y su memoria se mantienen aquí. No hace falta generar un PDF ni publicar una página por cada avance.

## Próxima fase de investigación

[Plan de nueve puntos con ChatGPT](estudios/LAB-006/TABLERO.md) · [Abrir el tablero exclusivo de Cascada v3 en Jira](https://johanriascos7777.atlassian.net/jira/software/projects/CHATGPT/boards/72)

Las letras A a F ordenan las preguntas acordadas. Son líneas propuestas, sin resultados propios todavía. La [ficha LAB-006 original](estudios/LAB-006/PLAN.md) conserva su alcance prospectivo, en particular la réplica de EUR/GBP. La línea F recoge ese antecedente. Esta guía no cambia su protocolo.

| Línea | Pregunta que debe poder refutarse | Entrega prevista |
|---|---|---|
| 006A · Revisión crítica | ¿Cambian las conclusiones al variar el coste, el plazo, la fuente o el tratamiento de episodios solapados? | Tabla de sensibilidad y lista de conclusiones que se mantienen, se limitan o se retiran. |
| 006B · Agotamiento | A distancia y volatilidad comparables, ¿la pérdida de impulso anticipa una menor extensión adversa? | Contraste por periodo frente a un control de hora, par, espacio y volatilidad. |
| 006C · Madurez | ¿El primer rebote y la recuperación persistente se distinguen con información disponible al decidir? | Trayectorias con el precio, el desplazamiento de la media, el retroceso y la duración medidos por separado. |
| 006D · Regímenes | ¿Se repite la relación en otros instrumentos y entornos de mercado? | Comparación temporal con y sin EUR/GBP. Los grupos se definen en desarrollo y se conservan en evaluación. |
| 006E · Confirmación | ¿Una confirmación aporta más que esperar el mismo tiempo? | Oportunidades perdidas y ganadas, cobertura, coste y retroceso adverso desde el primer instante disponible. |
| 006F · Réplica prospectiva | ¿Los hallazgos sobreviven en semanas sin examinar? | Diseño fechado antes de ver los desenlaces, con margen útil, horizonte, controles y criterio de parada. |

**Orden de trabajo propuesto.** Empezar por A. Delimitar la reserva de F antes de explorar B y C con datos históricos. Usar D y E para cuestionar los resultados. Ejecutar F una vez cerrado el protocolo. Las alertas hasta A297 ya se estudiaron.

## Cómo dejar constancia de cada decisión

1. **Antes de mirar el resultado**, abrir la [ficha](memoria/FICHA.md). Especificar predicción, hipótesis rival, datos disponibles al decidir, muestra, medida principal, umbral útil y criterio de refutación. Identificar la versión del plan.
2. **Al medir**, conservar por separado el diseño, el método de reproducción, la tabla de resultados y las incidencias. Identificar cada ejecución por estudio, fecha UTC y corte de datos. Si cambia el criterio, documentar la variante sin sustituir el resultado inicial.
3. **Al revisar**, registrar la objeción más fuerte, el efecto con su intervalo, los denominadores, las ausencias y la sensibilidad. Separar calidad de la señal y ejecución. Conservar también los resultados negativos, inconclusos e inválidos.
4. **Al decidir**, actualizar el [índice](memoria/INDEX.md) y enlazar el informe detallado. Dejar explícito qué se decidió, por qué, qué evidencia cambiaría la decisión y quién la revisó. Una ampliación posterior conserva el corte original.

## Si compartimos una investigación

Preparar una sola página de síntesis por estudio con su identificador, fecha de corte, pregunta, hallazgo principal, mejor explicación rival, limitación, dictamen y siguiente prueba. Enlazar la versión revisada cuando exista un destino privado autorizado. Las rutas locales de esta guía solo funcionan en el equipo que tiene los archivos.

Mantener datos por alerta, capturas de cuentas, velas originales, credenciales y registros de ejecución en almacenamiento privado. Revisar permisos y derechos de uso antes de publicar material derivado. Una tarea del equipo puede enlazar la síntesis y describir el trabajo pendiente sin duplicar las cifras.
