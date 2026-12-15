# Decisiones del laboratorio

[Inicio](../README.md) · [Estudios](INDEX.md) · [Hipótesis](HIPOTESIS.md)

## 15 de diciembre de 2026 · Un único lugar de consulta

El laboratorio se mantiene en `investigacion/` dentro de `main`. El [plan de nueve puntos](../estudios/LAB-006/TABLERO.md) se puede consultar sin conexión. Jira conserva las tareas. Confluence queda en pausa y los dos PDF previos se conservan para consulta local. Las cinco Skills permanecen en `.agents/skills/` para que Codex pueda encontrarlas.

Cada estudio conserva la metodología y los resultados agregados. Los datos individuales, los informes detallados y el generador con ejemplos de posiciones se guardan fuera de Git. Los enlaces antiguos de Jira que empiezan por `docs/research/lab/` se resuelven desde el [índice local](INDEX.md). Las referencias de Cascada 3TF anteriores a LAB-001 permanecen en [su ubicación original](../../docs/research/cascada-3tf/RESULTADO.md).

### Integridad del traslado

Se conservaron las 142 entradas selladas del 14 de diciembre con sus rutas originales en el [archivo privado del corte](../datos-privados/LAB-003/corte-original-2026-12-14.zip). Para verificarlo, extraerlo en un directorio temporal vacío y ejecutar allí `shasum -a 256 -c research-data/LAB-003/integridad.sha256`. No extraer el archivo sobre el proyecto.

En una copia aislada se reprodujeron LAB-002 a LAB-005. Los 17 CSV de resultados agregados coincidieron byte por byte. El inventario de LAB-001 conserva las huellas de las fuentes y actualiza su ubicación. La prueba confirma que el traslado conserva los resultados anteriores. La reserva prospectiva queda sin abrir.

## 14 de diciembre de 2026 · Conservar el disparo de referencia

[LAB-002](../estudios/LAB-002/RESULTADO.md) y [LAB-003](../estudios/LAB-003/RESULTADO.md) muestran que el horizonte, la demora y el coste alteran la interpretación de la señal. [LAB-004](../estudios/LAB-004/RESULTADO.md) y [LAB-005](../estudios/LAB-005/RESULTADO.md) dejan abierta la estabilidad de la ventaja entre periodos y pares. Falta replicar los resultados en semanas nuevas y medir las oportunidades perdidas.

Se mantiene Cascada v3 sin cambios. Una modificación futura de la aplicación requiere una propuesta respaldada por evidencia, autorización expresa y trabajo en una rama separada.
