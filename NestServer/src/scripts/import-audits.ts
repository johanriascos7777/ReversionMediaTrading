// Importación local sin AppModule, broker ni motor de mercado. Las repeticiones no sobrescriben.
import { MikroORM } from '@mikro-orm/mysql';
import { strict as assert } from 'node:assert';
import { readFile } from 'node:fs/promises';
import { basename, join, resolve } from 'node:path';
import config from '../mikro-orm.config';
import { AuditFiles, digest } from '../audits/audit-files';
import { AuditsService } from '../audits/audits.service';
import { parseInput } from '../audits/audit-input';
import { ExecutionPosition } from '../execution/execution-position.entity';
import { AlertLog } from '../alerts/alert-log.entity';

type Entry = {
  key: string;
  status: string;
  observations: string;
  imageNote: string;
  image: { file: string; sha256: string; size: number } | null;
  alerta?: number;
  operacion?: number;
  par?: string;
};

async function run() {
  const input = process.argv[2];
  if (!input) throw new Error('Indica la carpeta del respaldo de auditorías.');
  if (!['localhost', '127.0.0.1', '::1'].includes(config.host ?? ''))
    throw new Error('Solo MySQL local.');
  const folder = resolve(input);
  const bundle = JSON.parse(
    await readFile(join(folder, 'auditorias.json'), 'utf8'),
  ) as { version: number; auditorias: Entry[] };
  assert(bundle.version === 1 && Array.isArray(bundle.auditorias));
  const rows = bundle.auditorias;
  assert.equal(
    new Set(rows.map((a) => a.key)).size,
    rows.length,
    'Claves repetidas',
  );
  const orm = await MikroORM.init({ ...config, debug: false });
  try {
    const service = new AuditsService(orm.em, new AuditFiles());
    const em = orm.em.fork();
    const pending: Array<{ key: string; json: string; file: Buffer[] }> = [];
    for (const row of rows) {
      if (row.alerta != null) {
        assert.equal(row.key, 'alert-' + row.alerta);
        const alert = await em.findOneOrFail(
          AlertLog,
          { id: row.alerta },
          { fields: ['id', 'symbol'] },
        );
        assert.equal(alert.symbol, row.par);
      }
      if (row.operacion != null) {
        const pos = await em.findOneOrFail(
          ExecutionPosition,
          { id: row.operacion },
          { fields: ['id', 'alertLogId'] },
        );
        assert.equal(
          pos.alertLogId != null ? 'alert-' + pos.alertLogId : 'op-' + pos.id,
          row.key,
        );
      }
      const file: Buffer[] = [];
      if (row.image) {
        assert.equal(basename(row.image.file), row.image.file);
        const bytes = await readFile(join(folder, row.image.file));
        assert.equal(bytes.length, row.image.size);
        assert.equal(
          digest(bytes),
          row.image.sha256,
          'Captura diferente al respaldo',
        );
        file.push(bytes);
      }
      const json = JSON.stringify({
        status: row.status,
        observations: row.observations,
        revision: 0,
        images: row.image ? [{ note: row.imageNote }] : [],
      });
      parseInput(json, file.length);
      if (await service.get(row.key)) {
        console.log('Ya existe, se conserva', row.key);
      } else pending.push({ key: row.key, json, file });
    }
    for (const row of pending) {
      await service.save(row.key, row.json, row.file);
      const result = await service.get(row.key);
      assert(result);
      const entry = rows.find((r) => r.key === row.key)!;
      assert.equal(result.observations, entry.observations);
      assert.equal(result.status, entry.status);
      assert.equal(result.images.length, row.file.length);
      if (entry.image) {
        assert.equal(result.images[0].note, entry.imageNote);
        assert.equal(result.images[0].sha256, entry.image.sha256);
        for (const variant of ['thumb', 'full']) {
          assert(
            (await service.image(row.key, result.images[0].id, variant))
              .length > 0,
          );
        }
      }
    }
    console.log(
      'Auditorías importadas y verificadas:',
      pending.length,
      'de',
      rows.length,
    );
  } finally {
    await orm.close();
  }
}

run().catch((error: Error) => {
  console.error(error.message);
  process.exitCode = 1;
});
