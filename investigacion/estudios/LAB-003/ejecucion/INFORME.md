# LAB-003 · Auditoría de ejecución y fases

**Corte de lectura.** 14 de diciembre de 2026 a las 06:04:36 UTC. Las 254 filas v3 anteriores y una alerta posterior, la 289 de EUR/JPY, aún abierta en ese instante. La identidad, los retrasos de procesamiento, los bloqueos y las decisiones del copiloto se contrastaron contra las 255 filas de `alertas.json` del laboratorio, sin discrepancias. Las métricas al disparo proceden de ese mismo corte. El CSV se guarda localmente fuera de Git. Las métricas de posiciones cerradas se restringen a las 147 de Capital demo. Las filas sin entrada se mantienen para la auditoría de señal. La posibilidad de observar verde depende de haber abierto y del momento en que terminó el seguimiento.

## Correspondencia con las capturas

Las marcas del gráfico, el cierre M1, la creación de la solicitud y la primera muestra corresponden a instantes distintos. La apertura del panel no acredita la hora de ejecución. Los identificadores de alerta y posición pertenecen a series distintas.

[Detalle individual de uso local](../../../datos-privados/LAB-003/expedientes/EJECUCION.md).

## Cobertura de ejecución

Hay 147 posiciones cerradas, 1 abierta, 53 intentos fallidos, 12 bloqueos y 42 filas sin posición ni bloqueo. En 52 de los intentos fallidos figura fin por broker. No representan una trayectoria ejecutada. El plazo de las 255 alertas coincide con el sello UTC de señal más 175 minutos. De 176 veredictos guardados hubo 3 tomar, 64 dudosa y 109 no tomar. En las cerradas, los 94 veredictos de automáticas se guardaron después de la solicitud. Uno se guardó antes de una apertura desde Telegram. Estas marcas no acreditan recepción ni disponibilidad de un veredicto al cruce.

- En las 147 cerradas, 128 tuvieron verde en fases y 113 en muestras. Las 16.174 muestras espaciadas aproximadamente un minuto omitieron 15 de 128 verdes observados por el seguimiento de mayor frecuencia.
- El coste modelado de un pip cambió 9 casos de sin verde registrado a con verde y 2 en sentido opuesto. Los 126 positivos comunes y 10 sin verde en ambos completan los 147. El contrafactual de coste conserva posición y tiempo observado.
- Se marcaron huecos internos en 17 posiciones. En 12, la hora de cierre registrada excedió la última lectura por más de 60 s. Cuatro cumplen ambas condiciones. La cola puede reflejar un retraso administrativo, por lo que no se le asigna color.
- A los 5 minutos desde el seguimiento hubo 72 con verde, 61 sin verde con cobertura y 14 sin resolver. A los 10 minutos hubo 93, 41 y 13. Si los casos desconocidos se consideran todos sin o todos con verde, los límites descriptivos son 49,0 % a 58,5 % y 63,3 % a 72,1 %. El criterio conservador marca como inciertos los casos negativos con cualquier hueco, incluso posterior al plazo. Los 19 sin verde en su trayectoria observada tampoco equivalen a 19 señales de baja calidad.
- **Sensibilidad a la persistencia.** De las 147, las cantidades con algún tramo documentado de al menos 30, 60, 120 y 300 segundos fueron 106, 94, 75 y 47. La elección del mínimo cambia mucho la interpretación.
- **Verde breve seguido de verde persistente.** Restringiendo a las 122 cerradas sin hueco marcado y con desfase final de 0 a 60 s, 109 mostraron verde. Solo 20 tuvieron al menos 60 s en el primer tramo frente a 83 en algún tramo. El mejor valor se observó al menos diez minutos después del primer verde en 48 de esas 109. Es una sensibilidad descriptiva condicionada a la ejecución y al seguimiento. No es una recomendación de espera.

## Reproducibilidad y diccionario

Desde la raíz, usar `python3 -B investigacion/estudios/LAB-003/ejecucion/resumen.py` sobre el corte local. El archivo de resultados individuales `investigacion/datos-privados/LAB-003/ejecucion.csv` se agrupa por `alert_id` y está fuera de Git. SHA-256 inicial `0f2e68b2131819f1037a78ba8f3e845cbc4b813290f6f375ffa153e8181cbb67`. No incluye notas, identificadores de cuenta ni claves.

Para una nueva extracción en una copia de trabajo con destino vacío, ejecutar `node investigacion/estudios/LAB-003/ejecucion/audita.cjs 289`. El límite de ID es opcional. Se requieren los paquetes locales mysql2 y dotenv de NestServer. El script abre exclusivamente localhost con una instantánea de lectura y rollback. Está protegido contra sobrescritura. Una base mutable puede ofrecer otro estado para la misma alerta, especialmente si estaba abierta. [Consultas de contraste](casos.sql).

Los campos con prefijo `ej_` contienen la evidencia de ejecución. Las horas llevan sufijo `_utc`, las duraciones `_s` y las cantidades `_n`. Un vacío significa que la variable falta o no aplica. `intento_utc` incluye fallos. `apertura_panel_utc` conserva la solicitud de una posición vinculada demo válida. Reintentos múltiples y ambiguos se señalan sin imputar una ejecución. `mejora_entrada_pips` es la diferencia entre señal y apertura orientada a la dirección favorable. El primer spread disponible aproxima el de entrada.

Las series `capital_` y `pip1_` aplican por separado los criterios de [seguimiento](../../../../NestServer/src/execution/tracking/pnl.ts). El primer extremo anterior al verde se calcula sobre todos los rojos anteriores y se deja vacío sin verde. Los tramos se miden desde la primera hasta la última lectura positiva de cada fase, sin incluir el intervalo hasta una lectura negativa. Se excluyen fases verdes con hueco o secuencia inicial retrospectiva de los cálculos de duración. La marca de primer verde en la fase inicial puede haberse retrotraído al inicio del seguimiento. Este caso se marca indeterminado en las columnas de 5 y 10 minutos, lo que explica una observación menos en pip1 frente a LAB-001. Los campos `m1_` usan muestras de posiciones aproximadamente cada minuto, nunca velas OHLC. El movimiento se mide de la apertura al bid en compras y al offer en ventas.

El resumen se verificó por segunda agregación SQL para las comparaciones de tramos y pérdidas de muestreo. Una prueba sintética separada comprobó casos de verde único, hueco, seguimiento incompleto, rechazo y peor momento posterior. No se conectó al broker ni se modificó ninguna posición.
