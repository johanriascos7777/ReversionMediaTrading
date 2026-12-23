// Consulta local de solo lectura. No inicia el servidor, el motor ni el broker.
import { MikroORM } from '@mikro-orm/mysql';
import { existsSync } from 'node:fs';
import config from '../mikro-orm.config';
import { AuditFiles } from '../audits/audit-files';
import { AuditsService } from '../audits/audits.service';
import { ExecutionPosition } from '../execution/execution-position.entity';
import { AlertLog } from '../alerts/alert-log.entity';

async function run(inputs: string[]) {
  if (
    !inputs.length ||
    inputs.some((s) => !/^(?:op-|alert-)?[1-9]\d{0,9}$/.test(s))
  )
    throw new Error(
      'Indica números de operación o alertas, p. ej. 307 alert-387.',
    );
  if (!['localhost', '127.0.0.1', '::1'].includes(config.host ?? ''))
    throw new Error('Solo MySQL local.');

  const orm = await MikroORM.init({
    ...config,
    debug: false,
    ensureDatabase: false,
  });
  try {
    const em = orm.em.fork();
    const files = new AuditFiles();
    const service = new AuditsService(em, files);
    const pathFor = (id: string, variant: 'full' | 'thumb') => {
      const path = files.pathFor(id, variant);
      return existsSync(path) ? path : null;
    };
    async function lookup(input: string) {
      const id = Number(input.split('-').pop());
      const isAlert = input.startsWith('alert-');
      const row = isAlert
        ? await em.findOne(
            AlertLog,
            { id },
            { fields: ['symbol', 'direction'] },
          )
        : await em.findOne(
            ExecutionPosition,
            { id },
            { fields: ['symbol', 'direction', 'alertLogId'] },
          );
      if (!row) return { input, error: 'Registro inexistente' };
      const alertId = isAlert
        ? id
        : 'alertLogId' in row
          ? row.alertLogId
          : null;
      const key = alertId == null ? 'op-' + id : 'alert-' + alertId;
      const audit = await service.get(key);
      return {
        input,
        symbol: row.symbol,
        direction: row.direction,
        key,
        replyGuidance:
          'Responde al grano, con una idea breve por punto y sin introducción. Contesta primero las dudas. Añade consejos, recomendaciones o propuestas solo si aportan algo concreto.',
        audit: audit && {
          revision: audit.revision,
          status: audit.status,
          observations: audit.observations,
          reply: audit.reply,
          images: audit.images.map(({ id, timeframe, note }) => ({
            timeframe,
            note,
            thumb: pathFor(id, 'thumb'),
            full: pathFor(id, 'full'),
          })),
        },
      };
    }
    const results = await Promise.all(inputs.map(lookup));
    console.log(JSON.stringify(results, null, 2));
  } finally {
    await orm.close();
  }
}

run(process.argv.slice(2)).catch((error: Error) => {
  console.error(error.message);
  process.exitCode = 1;
});
