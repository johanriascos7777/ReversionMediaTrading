---
name: rmt-replay-engineering
description: Reproduce offline la lógica de Cascada v3 y contrasta Python, TypeScript, fixtures y contratos observados de ReversionMediaTrading. Úsala para comprobar equivalencia, explicar diferencias o preparar una simulación aislada sin broker.
---

# Reproducir el contrato correcto

Identifica el estudio y revisión en el [registro](../../../investigacion/memoria/INDEX.md). Consulta `NestServer/src/cascade/cascadeEngine.ts`, `market/market.service.ts` y `alerts/alerts.service.ts` para distinguir la regla pura, la emisión y la ejecución. La ruta React `/experimental` no está en el enrutador revisado en LAB-001. El replay aporta una comprobación técnica y no habilita cambios en producción.

## Selecciona la comprobación

- Para regresión de alertas usa [los comandos de LAB-001](../../../investigacion/estudios/LAB-001/RESULTADO.md#reproducción). Verifica el aislamiento de `test/replay/replay-harness.ts` antes de ejecutar una revisión distinta. El arnés sustituye red y persistencia, omite ejecución, desactiva el copiloto y fuerza las dos salidas. `--check` compara hora, símbolo, dirección y precio redondeado en orden. Conserva las referencias originales.
- Para fidelidad X4 usa `export_fidelity.py` y `test/replay/cascade-fidelity.ts` con el mismo CSV y calentamiento. El exportador importa `riesgo.py`, que también imprime sus tablas. El comparador está escrito para EUR/USD y puede salir con código cero aunque difiera. Cuenta conjuntos exclusivos, coincidencia por hora y lado, discrepancias de pips y contratos sin resolver. Localiza el primer desvío antes de interpretar las diferencias posteriores por bloqueo.
- Para contrastar con ejecución revisa por separado `CASCADE_STOP_EXIT`, `CASCADE_TARGET_EXIT`, niveles presentes en la posición, `positionEnded` y restauración. Si no hay configuración histórica, identifica qué supusiste. El stop y el objetivo de `features.contract` por sí solos no prueban qué terminó la posición.

## Diagnóstico de divergencias

Ancla `barTime` a la apertura de M1 y `at` al minuto siguiente. Comprueba orden de actualización M1 antes de cierres M5/M15, EMA inicial, ATR Wilder, últimos 60 cierres y 181 barras del extremo, calentamiento, duplicados y tamaño de pip JPY. Contrasta 175 barras disponibles en Python con 175 minutos de reloj en TypeScript al atravesar huecos. Comprueba si el minuto que libera el par vuelve a ser elegible. Separa el orden simulado de extremos OHLC del realmente observado.

Entrega versión, entorno, hash de datos, comando, supuestos, recuentos y primer ejemplo divergente reproducible. Usa salidas temporales y funciones puras para el laboratorio. No arranques la aplicación, descargues precios ni habilites servicios para reproducir los archivos locales.
