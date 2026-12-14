import 'reflect-metadata';
import { fork } from 'node:child_process';
import assert from 'node:assert/strict';
import { ExecutionController } from '../src/execution/execution.controller';
import { ExecutionTrackerService } from '../src/execution/tracking/execution-tracker.service';
import { ExecutionPnlPhase } from '../src/execution/tracking/pnl-phase.entity';
import { ExecutionPnlSample } from '../src/execution/tracking/pnl-sample.entity';
import dotenv from 'dotenv';
import { ExecutionPosition } from '../src/execution/execution-position.entity';
import { PendingSignal } from '../src/trade/pending-signal.entity';
import { AlertLog } from '../src/alerts/alert-log.entity';
import { MikroORM } from '@mikro-orm/mysql';
import { CapitalAdapter, capitalConfigFromEnv } from '../src/execution/capital/capital.adapter';
import { ExecutionService } from '../src/execution/execution.service';

async function main() {
  dotenv.config();
  const config = capitalConfigFromEnv(process.env);
  if (config?.env !== 'demo') throw new Error('El experimento requiere Capital.com demo');
  const ormConfig = require('../src/mikro-orm.config').default;
  const entities = [ExecutionPosition, PendingSignal, AlertLog, ExecutionPnlPhase, ExecutionPnlSample];
  const orm = await MikroORM.init({ ...ormConfig, entities, entitiesTs: entities });
  try {
    const symbol = process.argv[2] ?? 'EUR/USD';
    if (process.send && process.argv[3] === '--open-worker') {
      const service = new ExecutionService(orm.em, [new CapitalAdapter(config)], process.env);
      const opened = await service.open({ symbol, direction: 'BUY', size: 100, source: 'dev-exp' });
      console.log('Operación de prueba registrada', opened.id);
      assert.ok(opened.dealId, 'Falta confirmación del broker');
      process.send({ id: opened.id, dealId: opened.dealId });
      await new Promise(() => setInterval(() => {}, 60000));
    }
    const opened = await new Promise<{ id: number; dealId: string }>((resolve, reject) => {
      const child = fork(__filename, [symbol, '--open-worker'], { execArgv: ['-r', 'ts-node/register'] });
      let position: { id: number; dealId: string } | undefined;
      child.once('error', reject);
      child.once('message', (message: { id: number; dealId: string }) => {
        position = message;
        child.kill('SIGKILL');
      });
      child.once('exit', (code, signal) => {
        if (position && signal === 'SIGKILL') resolve(position);
        else reject(new Error(`El proceso de apertura terminó con ${signal ?? code}`));
      });
    });
    const adapter = new CapitalAdapter(config);
    const restarted = new ExecutionService(orm.em, [adapter], process.env);
    const tracker = new ExecutionTrackerService(orm.em, restarted);
    const controller = new ExecutionController(restarted, tracker);
    try {
      assert.ok((await adapter.positions()).some(p => p.dealId === opened.dealId));
      await assert.rejects(
        restarted.open({ symbol, direction: 'BUY', size: 100, source: 'dev-exp' }),
        { status: 409 },
      );
      const row = (await controller.table()).rows.find(p => p.id === opened.id);
      assert.equal(row?.accountStatus, 'dev-exp');
      assert.equal(row.status, 'open');
    } finally {
      await restarted.close(opened.id, 'dev-exp');
    }
    assert.ok(!(await adapter.positions()).some(p => p.dealId === opened.dealId));
    assert.equal((await controller.table()).rows.find(p => p.id === opened.id)?.status, 'closed');
  } finally {
    await orm.close();
  }
}

main().catch(err => {
  console.error(err instanceof Error ? err.message : err);
  process.exitCode = 1;
});
