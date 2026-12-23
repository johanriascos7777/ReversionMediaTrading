import { MikroORM } from '@mikro-orm/mysql';
import { readFileSync } from 'node:fs';
import config from '../mikro-orm.config';
import { AuditFiles } from '../audits/audit-files';
import { AuditsService } from '../audits/audits.service';

async function run() {
  const [key, revision, version = '0'] = process.argv.slice(2);
  if (
    !key ||
    !/^[1-9]\d*$/.test(revision) ||
    !/^\d+$/.test(version) ||
    process.stdin.isTTY
  )
    throw new Error(
      'Indica clave, revisión y versión de respuesta. Envía la lista JSON por entrada estándar.',
    );
  if (!['localhost', '127.0.0.1', '::1'].includes(config.host ?? ''))
    throw new Error('Solo MySQL local.');
  const json = readFileSync(0, 'utf8');
  const orm = await MikroORM.init({
    ...config,
    debug: false,
    ensureDatabase: false,
  });
  try {
    const service = new AuditsService(orm.em, new AuditFiles());
    const saved = await service.saveReply(
      key,
      Number(revision),
      Number(version),
      json,
    );
    console.log(JSON.stringify(saved));
  } finally {
    await orm.close();
  }
}

run().catch((error: Error) => {
  console.error(error.message);
  process.exitCode = 1;
});
