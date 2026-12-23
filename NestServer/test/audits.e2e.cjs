// Después de npm run build. MySQL local, esquema aleatorio, sin AppModule ni credenciales de broker.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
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
const { corsOptions } = require('../dist/cors');
const { AuditsModule } = require('../dist/audits/audits.module');
const { AuditsService } = require('../dist/audits/audits.service');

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
  const timeframeMigration = 'Migration20261219000000';
  const replyMigration = 'Migration20261219010000';
  try {
    const db = orm.em.getConnection();
    await db.execute(
      'create table alert_log (id int primary key, symbol varchar(20), direction varchar(4))',
    );
    await db.execute(
      "insert into alert_log values (7,'EUR/JPY','BUY'),(8,'GBP/USD','SELL')",
    );
    await db.execute(
      'create table execution_position (id int primary key, alert_log_id int null, symbol varchar(20), direction varchar(4))',
    );
    await db.execute(
      "insert into execution_position values (8,null,'GBP/USD','SELL'),(9,7,'EUR/JPY','BUY')",
    );
    await orm.migrator.up({ migrations: [name] });
    assert.equal((await orm.migrator.getExecuted()).length, 1);
    await orm.migrator.down({ migrations: [name] });
    await orm.migrator.up({ migrations: [name] });
    await db.execute(
      "insert into operation_audit values ('op-8','correcta','',1,now(),now())",
    );
    await db.execute(
      "insert into operation_audit_image values (?, 'op-8', ?, 'previa', 0)",
      [randomUUID(), 'a'.repeat(64)],
    );
    await orm.migrator.up({ migrations: [timeframeMigration] });
    assert.deepEqual(
      await db.execute('select note, timeframe from operation_audit_image'),
      [{ note: 'previa', timeframe: null }],
    );
    await orm.migrator.down({ migrations: [timeframeMigration] });
    await db.execute(
      'alter table operation_audit_image add column timeframe varchar(3) null',
    );
    await orm.migrator.up({ migrations: [timeframeMigration] });
    await orm.migrator.up({ migrations: [replyMigration] });
    assert.deepEqual(await db.execute('select reply from operation_audit'), [
      { reply: null },
    ]);
    await orm.migrator.down({ migrations: [replyMigration] });
    await db.execute('alter table operation_audit add column reply json null');
    await orm.migrator.up({ migrations: [replyMigration] });
    await db.execute("delete from operation_audit where audit_key = 'op-8'");
  } finally {
    await orm.close();
  }

  const module = await Test.createTestingModule({
    imports: [MikroOrmModule.forRoot(options), AuditsModule],
  }).compile();
  app = module.createNestApplication({ logger: false });
  app.enableCors(corsOptions);
  await app.init();
  const api = request(app.getHttpServer());
  const raw = await sharp({
    create: { width: 1250, height: 780, channels: 3, background: '#259589' },
  })
    .png()
    .toBuffer();
  const second = await sharp(raw).negate().png().toBuffer();
  const send = (key, revision, images = [], status = 'correcta') =>
    api
      .put('/audits/' + key)
      .set('Origin', 'http://localhost:5174')
      .field(
        'audit',
        JSON.stringify({
          status,
          observations: 'Notas del gráfico',
          revision,
          images,
        }),
      );
  const upload = (req, data) => req.attach('images', data, 'grafico.png');
  await api
    .options('/audits/alert-7')
    .set('Origin', 'http://localhost:5174')
    .set('Access-Control-Request-Method', 'PUT')
    .expect('Access-Control-Allow-Methods', /\bPUT\b/)
    .expect(204);
  await send('alert-7', 0).set('Origin', 'https://example.org').expect(403);
  await api.get('/audits').set('Origin', 'https://example.org').expect(403);
  await api.get('/audits/alert-7').expect(200, { audit: null });
  await send('op-9', 0).expect(409);
  await send('alert-10', 0).expect(404);
  await send('op-8', 0).expect(200);
  await upload(
    send('alert-7', 0, [{ note: '' }]),
    Buffer.from('invalid'),
  ).expect(400);
  const images = [
    { note: 'entrada', timeframe: '1m' },
    { note: '', timeframe: '5m' },
  ];
  await upload(send('alert-7', 0, [{ note: '', timeframe: '1h' }]), raw).expect(
    400,
  );
  await upload(upload(send('alert-7', 0, images), raw), raw).expect(400);
  await upload(
    upload(send('alert-7', 0, images, 'no_aprobado'), raw),
    second,
  ).expect(200);
  const get = async () =>
    (await api.get('/audits/alert-7').expect(200)).body.audit;
  const first = await get();
  assert.equal(first.reply, null);
  assert.equal(first.status, 'no_aprobado');
  await api
    .get('/audits')
    .expect(200, { 'op-8': 'correcta', 'alert-7': 'no_aprobado' });
  assert.equal(first.observations, 'Notas del gráfico');
  assert.deepEqual(
    first.images.map(({ note, timeframe }) => ({ note, timeframe })),
    images,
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
  const service = app.get(AuditsService);
  const items = [
    { kind: 'respuesta', text: 'La primera imagen es de 1m.' },
    { kind: 'consejo', text: 'Incluye la hora en la nota.' },
    { kind: 'recomendacion', text: 'Conserva el eje de precios.' },
    { kind: 'propuesta', text: 'Añade una captura de 15m.' },
  ];
  const reply = { version: 1, items };
  const writeReply = (body, revision = 1, version = 0) =>
    service.saveReply('alert-7', revision, version, JSON.stringify(body));
  for (const invalid of [
    [],
    [{ kind: 'otro', text: 'texto' }],
    [{ kind: 'respuesta', text: ' ' }],
    [{ kind: 'respuesta', text: 'varias\nlíneas' }],
    [{ kind: 'respuesta', text: 'a'.repeat(501) }],
  ]) {
    await assert.rejects(writeReply(invalid), { status: 400 });
  }
  await assert.rejects(
    service.saveReply('alert-8', 1, 0, JSON.stringify(items)),
    { status: 404 },
  );
  const written = JSON.parse(
    execFileSync(
      process.execPath,
      ['dist/scripts/reply-audit.js', 'alert-7', '1'],
      {
        env: { ...process.env, DB_NAME: dbName },
        input: JSON.stringify(items),
        encoding: 'utf8',
      },
    ),
  );
  assert.deepEqual(written.reply, reply);
  assert.deepEqual(await get(), { ...first, reply });
  await assert.rejects(writeReply(items), { status: 409 });
  const [op, alert, standalone] = JSON.parse(
    execFileSync(
      process.execPath,
      ['dist/scripts/read-audit.js', '9', 'alert-7', '8'],
      {
        env: { ...process.env, DB_NAME: dbName },
        encoding: 'utf8',
      },
    ),
  );
  assert.equal(op.key, 'alert-7');
  assert.match(op.replyGuidance, /al grano/);
  assert.equal(op.audit.revision, 1);
  assert.deepEqual(op.audit.reply, reply);
  assert.deepEqual(op.audit, alert.audit);
  assert.equal(standalone.key, 'op-8');
  assert.equal(standalone.audit.reply, null);
  assert.deepEqual(standalone.audit.images, []);
  assert.equal(op.audit.images[0].timeframe, '1m');
  assert.equal(op.audit.images[0].note, 'entrada');
  assert.deepEqual(
    await sharp(op.audit.images[0].full).raw().toBuffer(),
    await sharp(raw).raw().toBuffer(),
  );
  assert.equal((await sharp(op.audit.images[0].thumb).metadata()).width, 720);
  await api.get('/audits/op-8' + media + 'full').expect(404);
  await send('alert-8', 0, [a]).expect(400);
  await send('alert-7', 0).expect(409);
  await send('alert-7', 1, [
    { id: b.id, note: 'contexto', timeframe: '15m' },
  ]).expect(200);
  assert.deepEqual((await get()).reply, reply);
  await assert.rejects(writeReply(items, 1, 1), { status: 409 });
  await writeReply([items[3]], 2, 1);
  assert.deepEqual((await get()).reply, { version: 2, items: [items[3]] });
  assert.deepEqual((await get()).images, [
    { ...b, note: 'contexto', timeframe: '15m' },
  ]);
  await send('alert-7', 2, [{ id: b.id, note: 'edición antigua' }]).expect(200);
  assert.deepEqual(
    (await get()).images.map((img) => img.timeframe),
    ['15m'],
  );
  await api.get('/audits/alert-7' + media + 'full').expect(404);
  await send('alert-7', 3).expect(200);
  assert.equal((await get()).images.length, 0);
  await api
    .get('/audits')
    .expect(200, { 'op-8': 'correcta', 'alert-7': 'correcta' });
});
