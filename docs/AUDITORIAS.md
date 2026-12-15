# Auditorías de operaciones

En el menú, abre **Operaciones** (`/tabla`) para consultar el historial y editar las auditorías. El inicio (`/`) conserva el panel de señales y no carga la tabla. La columna de auditoría solo consulta los estados. Al abrir una ficha se cargan las miniaturas y al pulsar una captura se abre la imagen completa.

## Datos y respaldo

- MySQL guarda el estado, las observaciones, la revisión y las fechas en `operation_audit`. La clave es `alert-<id>` para una alerta con o sin apertura. Las operaciones sin alerta usan `op-<id>`.
- `operation_audit_image` relaciona cada captura con una auditoría. Conserva su posición, nota y SHA-256 del archivo recibido. La misma captura se puede usar en auditorías distintas. Dentro de una ficha se rechazan los duplicados.
- Las imágenes de resolución completa se guardan en WebP sin pérdida. Cada una tiene una vista previa de hasta 720 píxeles de ancho. Se admiten hasta ocho capturas por auditoría, en PNG, JPEG o WebP estático, con un límite de 10 MB y 24 megapíxeles por archivo.
- El directorio predeterminado es `~/ReversionMediaTrading-Storage/auditorias/` bajo la cuenta que ejecuta Nest. Para elegir otro se usa `AUDIT_STORAGE_DIR` con una ruta absoluta. Cambiar esa variable requiere trasladar el directorio existente y conservar sus subdirectorios. La aplicación usa archivos locales y el acceso a la API de auditorías se restringe al equipo local. Las capturas de Torre de Control siguen su flujo independiente.

Para respaldar las auditorías hay que copiar **las dos tablas y el directorio de imágenes** durante un intervalo sin ediciones. El respaldo de la migración inicial en Descargas es una instantánea y no se actualiza al guardar nuevas fichas. El navegador conserva los datos anteriores. Los cambios posteriores de una versión antigua en IndexedDB no se sincronizan con MySQL.

## Migración en otro entorno

La migración de MikroORM es aditiva. El servidor de desarrollo puede haber creado estas tablas al sincronizar el esquema. La migración registra la versión y admite tablas ya creadas. Se impide revertirla si existen auditorías.

Desde `NestServer/`, con las dependencias del archivo de bloqueo instaladas y la configuración local de MySQL disponible, estos comandos compilan el código y aplican únicamente la migración de auditorías. No se necesita levantar el servidor de mercado.

```sh
npm ci
npm run build
node --env-file=.env node_modules/@mikro-orm/cli/cli.js migration:up --only Migration20261215000000
```

Para importar una copia del formato inicial, indicar la carpeta que contiene `auditorias.json` y los archivos de imagen. El importador verifica las referencias, los tamaños y las huellas, y omite las claves ya guardadas. La fecha de creación en MySQL de las fichas importadas corresponde a la importación. La versión anterior no registraba cuándo se escribió la auditoría.

```sh
node --env-file=.env dist/scripts/import-audits.js "/ruta/al/respaldo"
```

El verificador de integración usa un esquema MySQL temporal con nombre aleatorio y archivos temporales. Necesita permisos para crear y retirar su propio esquema. Comprueba la migración, la edición con revisiones, las imágenes, la propiedad de las referencias y la protección ante duplicados.

```sh
node --env-file=.env --test test/audits.e2e.cjs
```
