// Después de npm run build. MySQL local, esquema aleatorio, sin AppModule ni credenciales de broker.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { mkdtemp, rm } = require('node:fs/promises');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { MikroORM } = require('@mikro-orm/mysql');
const { MikroOrmModule } = require('@mikro-orm/nestjs');
const { Test } = require('@nestjs/testing');
const mysql = require('mysql2/promise');
const request = require('supertest');
const sharp = require('sharp');
const cfg = require('../dist/mikro-orm.config').default;
const { AuditsModule } = require('../dist/audits/audits.module');

test('Auditorías locales, migración, edición, imágenes y concurrencia', async (t) => {
  assert(['127.0.0.1', 'localhost', '::1'].includes(cfg.host));
  const dbName = 'rmt_aud_test_' + randomUUID().replaceAll('-', '');
  const admin = await mysql.createConnection({
    host: cfg.host,
    port: cfg.port,
    user: cfg.user,
    password: cfg.password,
  });
  let app;
  await admin.query('create database ??', [dbName]);
  const dir = await mkdtemp(join(tmpdir(), 'rmt-audit-e2e-'));
  t.after(async () => {
    if (app) await app.close();
    try {
      await admin.query('drop database ??', [dbName]);
    } finally {
      await admin.end();
    }
    await rm(dir, { recursive: true, force: true });
  });
  process.env.AUDIT_STORAGE_DIR = dir;
  const options = {
    ...cfg,
    dbName,
    debug: false,
    migrations: { ...cfg.migrations, snapshot: false },
  };
  const orm = await MikroORM.init(options);
  const name = 'Migration20261215000000';
  try {
    const db = orm.em.getConnection();
    await db.execute('create table alert_log (id int primary key)');
    await db.execute('insert into alert_log values (7),(8)');
    await db.execute(
      'create table execution_position (id int primary key, alert_log_id int null)',
    );
    await db.execute('insert into execution_position values (8,null),(9,7)');
    await orm.migrator.up({ migrations: [name] });
    assert.equal((await orm.migrator.getExecuted()).length, 1);
    await orm.migrator.down({ migrations: [name] });
    await orm.migrator.up({ migrations: [name] });
  } finally {
    await orm.close();
  }

  const module = await Test.createTestingModule({
    imports: [MikroOrmModule.forRoot(options), AuditsModule],
  }).compile();
  app = module.createNestApplication({ logger: false });
  await app.init();
  const api = request(app.getHttpServer());
  const raw = await sharp({
    create: { width: 1250, height: 780, channels: 3, background: '#259589' },
  })
    .png()
    .toBuffer();
  const second = await sharp(raw).negate().png().toBuffer();
  const send = (key, revision, images = []) =>
    api
      .put('/audits/' + key)
      .set('Origin', 'http://localhost:5174')
      .field(
        'audit',
        JSON.stringify({
          status: 'correcta',
          observations: 'Notas del gráfico',
          revision,
          images,
        }),
      );
  const upload = (req, data) => req.attach('images', data, 'grafico.png');
  await api.get('/audits').set('Origin', 'https://example.org').expect(403);
  await api.get('/audits/alert-7').expect(200, { audit: null });
  await send('op-9', 0).expect(409);
  await send('alert-10', 0).expect(404);
  await send('op-8', 0).expect(200);
  await upload(
    send('alert-7', 0, [{ note: '' }]),
    Buffer.from('invalid'),
  ).expect(400);
  const images = [{ note: 'M1' }, { note: 'M5' }];
  await upload(upload(send('alert-7', 0, images), raw), raw).expect(400);
  await upload(upload(send('alert-7', 0, images), raw), second).expect(200);
  const get = async () =>
    (await api.get('/audits/alert-7').expect(200)).body.audit;
  const first = await get();
  assert.equal(first.observations, 'Notas del gráfico');
  assert.deepEqual(
    first.images.map((img) => img.note),
    ['M1', 'M5'],
  );
  const [a, b] = first.images;
  const media = '/images/' + a.id + '/';
  const full = await api.get('/audits/alert-7' + media + 'full').expect(200);
  assert.deepEqual(
    await sharp(full.body).raw().toBuffer(),
    await sharp(raw).raw().toBuffer(),
  );
  const preview = await api
    .get('/audits/alert-7' + media + 'thumb')
    .expect(200);
  assert.equal((await sharp(preview.body).metadata()).width, 720);
  await api.get('/audits/op-8' + media + 'full').expect(404);
  await send('alert-8', 0, [a]).expect(400);
  await send('alert-7', 0).expect(409);
  await send('alert-7', 1, [{ id: b.id, note: 'M15' }]).expect(200);
  assert.deepEqual(
    (await get()).images.map((img) => img.note),
    ['M15'],
  );
  await api.get('/audits/alert-7' + media + 'full').expect(404);
  await send('alert-7', 2).expect(200);
  assert.equal((await get()).images.length, 0);
  await api
    .get('/audits')
    .expect(200, { 'op-8': 'correcta', 'alert-7': 'correcta' });
});
