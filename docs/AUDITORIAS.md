# Auditorías de operaciones

En el menú, abre **Operaciones** (`/tabla`) para consultar el historial y editar las auditorías. El inicio (`/`) conserva el panel de señales y no carga la tabla. La columna de auditoría solo consulta los estados. Al abrir una ficha se cargan las miniaturas y al pulsar una captura se abre la imagen completa.

El filtro **Estado de auditoría** se combina con **Par**, **Sesión** y **Origen**. Elige **Sin auditar** para ver las filas sin ficha guardada o **Todos** para quitar ese filtro. Las operaciones y sus alertas comparten el estado. Las filas y los resúmenes se actualizan al guardar. El filtro se aplica sobre las últimas 200 operaciones y 300 alertas v3 que consulta la tabla.

Elige **Correcta**, **Correcta con observación**, **Peligrosa** o **No aprobado**. Debajo de cada captura puedes marcar **15m**, **5m** o **1m**. La selección solo afecta a esa imagen y se guarda junto con su nota al pulsar **Guardar**. Las capturas sin etiquetar quedan sin temporalidad, incluidas las anteriores a esta función.

## Consulta local para revisar una operación

En `NestServer/`, con el código compilado y MySQL local disponible, se pueden consultar una o varias operaciones sin iniciar el servidor ni el broker. El comando acepta números de operación y claves de alerta.

```sh
npm run --silent audit:read -- 307
npm run --silent audit:read -- 307 308 alert-387
```

El resultado JSON indica el par, la dirección, la clave de auditoría y la ficha. El número de operación se resuelve mediante `execution_position.alert_log_id`, igual que en la tabla. Si existe el registro y aún no se ha guardado la ficha, `audit` vale `null`.

En `audit.images` cada elemento conserva su `timeframe`, su `note` y las rutas locales de la miniatura (`thumb`) y del gráfico completo (`full`). Abre la miniatura para orientarte y la imagen completa para leer precios, velas y horas. Una ruta nula indica que el archivo no está disponible. Si `timeframe` es nulo, no deduzcas el intervalo por el orden de las capturas. Las rutas se muestran solo en esta consulta local.

## Respuesta de ChatGPT

Debajo de las observaciones aparece una lista de solo lectura con desplazamiento propio. Al volver a la ventana de la tabla, la ficha abierta actualiza la respuesta sin sustituir tu borrador. Guardar la ficha conserva la respuesta y no inicia una consulta a un modelo.

Cuando el trader solicite una revisión, usa la `key` y la `audit.revision` devueltas por `audit:read`. Sigue la indicación interna `replyGuidance` y escribe una línea breve por punto. El tercer argumento es `audit.reply.version`, o cero para la primera respuesta. El comando recibe la lista completa por entrada estándar. Por ejemplo, para una ficha de prueba de revisión 1 con la clave `alert-7` y sin respuesta previa se usaría lo siguiente.

```sh
npm run --silent audit:reply -- alert-7 1 0 <<'JSON'
[
  {"kind":"respuesta","text":"La primera captura corresponde a 1m."},
  {"kind":"propuesta","text":"Añade una captura de 15m de la misma hora para comparar."}
]
JSON
```

Las categorías son `respuesta`, `consejo`, `recomendacion` y `propuesta`. El comando admite entre 1 y 20 puntos de hasta 500 caracteres cada uno. Si la ficha o su respuesta cambió durante el análisis, vuelve a leerla antes de actualizarla. Verifica el resultado con `audit:read`. La respuesta se escribe localmente y no modifica el estado, las observaciones ni las capturas del trader.

## Datos y respaldo

- MySQL guarda el estado, las observaciones, la respuesta con su versión (`reply`), la revisión y las fechas en `operation_audit`. La clave es `alert-<id>` para una alerta con o sin apertura. Las operaciones sin alerta usan `op-<id>`.
- `operation_audit_image` relaciona cada captura con una auditoría. Conserva su posición, temporalidad, nota y SHA-256 del archivo recibido. La misma captura se puede usar en auditorías distintas. Dentro de una ficha se rechazan los duplicados.
- Las imágenes de resolución completa se guardan en WebP sin pérdida. Cada una tiene una vista previa de hasta 720 píxeles de ancho. Se admiten hasta ocho capturas por auditoría, en PNG, JPEG o WebP estático, con un límite de 10 MB y 24 megapíxeles por archivo.
- El directorio predeterminado es `~/ReversionMediaTrading-Storage/auditorias/` bajo la cuenta que ejecuta Nest. Para elegir otro se usa `AUDIT_STORAGE_DIR` con una ruta absoluta. Cambiar esa variable requiere trasladar el directorio existente y conservar sus subdirectorios. La aplicación usa archivos locales y el acceso a la API de auditorías se restringe al equipo local. Las capturas de Torre de Control siguen su flujo independiente.

Para respaldar las auditorías hay que copiar **las dos tablas y el directorio de imágenes** durante un intervalo sin ediciones. El respaldo de la migración inicial en Descargas es una instantánea y no se actualiza al guardar nuevas fichas. El navegador conserva los datos anteriores. Los cambios posteriores de una versión antigua en IndexedDB no se sincronizan con MySQL.

## Migración en otro entorno

Las migraciones de MikroORM admiten las tablas y las columnas `timeframe` y `reply` ya creadas por la sincronización de desarrollo. La reversión se bloquea si eliminaría fichas, temporalidades o respuestas guardadas.

Desde `NestServer/`, con la configuración local de MySQL disponible, estos comandos compilan el código y aplican únicamente las migraciones de auditorías. No se necesita levantar el servidor de mercado.

```sh
npm ci
npm run build
node --env-file=.env node_modules/@mikro-orm/cli/cli.js migration:up --only Migration20261215000000,Migration20261219000000,Migration20261219010000
```

Para importar una copia del formato inicial, indicar la carpeta que contiene `auditorias.json` y los archivos de imagen. El importador verifica las referencias, los tamaños y las huellas, y omite las claves ya guardadas. La fecha de creación en MySQL de las fichas importadas corresponde a la importación. La versión anterior no registraba cuándo se escribió la auditoría.

```sh
node --env-file=.env dist/scripts/import-audits.js "/ruta/al/respaldo"
```

El verificador de integración usa un esquema MySQL temporal con nombre aleatorio y archivos temporales. Necesita permisos para crear y retirar su propio esquema. Comprueba las migraciones, CORS para el guardado, la edición con revisiones, las temporalidades, la lectura local, la propiedad de las referencias y la protección ante duplicados.

```sh
node --env-file=.env --test test/audits.e2e.cjs
```
