jest.mock('@mikro-orm/mysql', () => ({ EntityManager: class {} }));
jest.mock('@mikro-orm/core', () => ({ wrap: () => ({}) }));
jest.mock('@mikro-orm/decorators/legacy', () => {
  const noop = () => () => undefined;
  return {
    Entity: noop,
    PrimaryKey: noop,
    Property: noop,
    ManyToOne: noop,
    Unique: noop,
  };
});

import { ExecutionTrackerService } from './execution-tracker.service';
import { ExecutionController } from '../execution.controller';
import type { EntityManager } from '@mikro-orm/mysql';
import type { ExecutionService } from '../execution.service';
import { ExecutionPosition } from '../execution-position.entity';
import { ExecutionPnlPhase } from './pnl-phase.entity';
import { ExecutionPnlSample } from './pnl-sample.entity';
import type { BrokerPositionMark } from '../broker.types';
import { AuditFilterPipe } from '../../audits/audit-filter.pipe';
import { OperationAudit } from '../../audits/operation-audit.entity';

function memoryEm(positions: any[]) {
  const phases: any[] = [];
  const samples: any[] = [];
  const audits: Pick<OperationAudit, 'key' | 'status'>[] = [];
  const pending: any[] = [];
  const table = (e: any) =>
    e === ExecutionPosition
      ? positions
      : e === ExecutionPnlPhase
        ? phases
        : e === OperationAudit
          ? audits
          : samples;
  const match = (row: any, where: any) =>
    typeof where === 'number'
      ? row.id === where
      : Object.entries(where).every(([k, v]) => {
          if (v && typeof v === 'object' && '$in' in v && Array.isArray(v.$in))
            return v.$in.includes(row[k]);
          return v === null
            ? row[k] === null || row[k] === undefined
            : row[k] === v;
        });
  const em: any = {
    fork: () => em,
    find: async (e: any, where: any) => table(e).filter((r) => match(r, where)),
    findOne: async (e: any, where: any) =>
      table(e).find((r) => match(r, where)) ?? null,
    persist: (row: any) => pending.push(row),
    flush: async () => {
      for (const row of pending.splice(0)) {
        const list =
          row instanceof ExecutionPnlPhase
            ? phases
            : row instanceof ExecutionPnlSample
              ? samples
              : positions;
        row.id = list.length + 1;
        list.push(row);
      }
    },
  };
  return { em, phases, samples, audits };
}

const at = (s: number) => new Date(Date.UTC(2026, 9, 20, 5, 0, s));

function setup(
  position: Partial<ExecutionPosition>,
  quotes: Record<string, any> = {},
) {
  const row = Object.assign(new ExecutionPosition(), {
    id: 3,
    broker: 'fake',
    symbol: 'EUR/USD',
    direction: 'SELL',
    size: '1000.00',
    status: 'open',
    dealId: 'd3',
    openPrice: '1.12314',
    openedAt: at(0),
    ...position,
  });
  const { em, phases, samples, audits } = memoryEm([row]);
  let marks: BrokerPositionMark[] = [];
  const adapter: any = {
    id: 'fake',
    positions: async () => marks,
    quotes: async (symbols: string[]) =>
      Object.fromEntries(
        symbols.filter((s) => quotes[s]).map((s) => [s, quotes[s]]),
      ),
  };
  const execution: any = {
    adapter: (id: string) => (id === 'fake' ? adapter : undefined),
    closeGoneFromBroker: jest.fn(async (r: any, now: Date) => {
      r.status = 'closed';
      r.closedAt = now;
      r.closeReason = 'ya-cerrada-en-broker';
    }),
  };
  const tracker = new ExecutionTrackerService(
    em,
    execution,
    {} as NodeJS.ProcessEnv,
  );
  const mark = (bid: number, offer: number, upl: number | null = null) => {
    marks = [
      {
        dealId: 'd3',
        dealReference: 'p_x',
        brokerSymbol: 'EURUSD',
        direction: row.direction,
        size: 1000,
        level: 1.12314,
        bid,
        offer,
        upl,
      },
    ];
  };
  return {
    em,
    row,
    execution,
    tracker,
    phases,
    samples,
    audits,
    mark,
    setMarks: (m: any[]) => (marks = m),
  };
}

describe('ExecutionTrackerService', () => {
  beforeEach(() => jest.spyOn(console, 'log').mockImplementation(() => {}));
  afterEach(() => jest.restoreAllMocks());

  it('la tabla lee capital en un lote y conserva el desglose de todas las sesiones', async () => {
    const { row, tracker, execution, em, mark } = setup({ source: 'auto' });
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    mark(1.1229, 1.12297, 0.17);
    await tracker.tick(at(8));
    execution.list = async () => [
      row,
      { ...row, id: 4, openedAt: at(4 * 3600) },
      { ...row, id: 5, source: 'frontend' },
      { ...row, id: 6, symbol: 'GBP/JPY' },
      { ...row, id: 7, status: 'failed' },
    ];
    const controller = new ExecutionController(execution, tracker);
    const find = jest.spyOn(em, 'find');
    const result = await controller.table('200', 'EUR/USD', 'asian', 'auto');

    expect(find).toHaveBeenCalledTimes(1);
    expect(find).toHaveBeenCalledWith(
      ExecutionPnlPhase,
      { positionId: { $in: [3, 4] }, model: 'capital' },
      { orderBy: { positionId: 'ASC', seq: 'ASC' } },
    );
    expect(result.symbols).toEqual(['EUR/USD', 'GBP/JPY']);
    expect(result.rows).toHaveLength(1);
    expect(result.rows[0]).toMatchObject({
      id: 3,
      slackBeforeGreenSec: 8,
      greenPhases: 1,
      resultUsd: 0.17,
    });
    expect(result.rows[0].currentSpread).toBeCloseTo(0.00007, 6);
    expect(result.summary.operations).toBe(1);
    expect(result.bySession.map((s) => s.summary.operations)).toEqual([
      1, 1, 0,
    ]);
  });

  it('filtra por la ficha compartida o propia antes de resumir operaciones y alertas', async () => {
    const fixture = setup({
      source: 'auto',
      alertLogId: 7,
    });
    const { row, tracker, audits } = fixture;
    const execution = fixture.execution as ExecutionService;
    const manual = { ...row, id: 4, source: 'frontend', alertLogId: null };
    execution.list = jest
      .fn()
      .mockResolvedValue([
        row,
        manual,
        { ...row, id: 5, alertLogId: 8 },
        { ...manual, id: 6, openedAt: at(4 * 3600) },
      ]);
    execution.alertsWithPositions = jest.fn().mockResolvedValue(
      [7, 8, 9].map((id) => ({
        alert: { id, symbol: row.symbol, createdAt: row.openedAt },
        position: id === 7 ? row : null,
      })),
    );
    audits.push(
      { key: 'alert-7', status: 'peligrosa' },
      { key: 'op-4', status: 'correcta' },
      { key: 'op-6', status: 'peligrosa' },
      { key: 'alert-9', status: 'peligrosa' },
    );
    const controller = new ExecutionController(execution, tracker);
    const pipe = new AuditFilterPipe(fixture.em as EntityManager);
    const filter = await pipe.transform('peligrosa');
    const table = await controller.table('', row.symbol, 'asian', '', filter);
    expect(table.rows.map((r) => r.id)).toEqual([3]);
    expect(table.summary.operations).toBe(1);
    expect(table.bySession.map((s) => s.summary.operations)).toEqual([1, 1, 0]);
    const alerts = await controller.decisions('', row.symbol, '', filter);
    expect(alerts.rows.map((r) => r.alertId)).toEqual([7, 9]);
    expect(alerts.groups.tomada.alerts).toBe(1);
    expect(alerts.groups.dejada.alerts).toBe(1);

    const pending = await pipe.transform('sin_auditar');
    const auto = await controller.table('', '', '', 'auto', pending);
    expect(auto.rows.map((r) => r.id)).toEqual([5]);
    const remaining = await controller.decisions('', '', '', pending);
    expect(remaining.rows.map((r) => r.alertId)).toEqual([8]);
    expect(await pipe.transform(undefined)).toBeUndefined();
    await expect(pipe.transform('invalido')).rejects.toMatchObject({
      status: 400,
    });
  });

  it('agrupa ambos modelos por posición sin mezclar fases ni marcas en vivo', async () => {
    const { tracker, em, phases, mark } = setup({});
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    phases.push({ ...phases[0], positionId: 4, state: 'green' });
    const find = jest.spyOn(em, 'find');
    const summaries = await tracker.tracking([
      { id: 4, trackingSince: at(0) },
      { id: 3, trackingSince: at(0) },
      { id: 5, trackingSince: null },
    ]);

    expect(find).toHaveBeenCalledTimes(1);
    expect(summaries[3].models.capital.greenPhases).toBe(0);
    expect(summaries[3].models.pip1.phases).toBe(1);
    expect(summaries[4].models.capital.greenPhases).toBe(1);
    expect(summaries[4].models.pip1.phases).toBe(0);
    expect(summaries[4].live).toBeNull();
    expect(summaries[5].models.capital.phases).toBe(0);
    expect(await tracker.phases(5)).toEqual({ capital: [], pip1: [] });
  });

  it('omite la consulta de fases cuando la selección está vacía', async () => {
    const { tracker, execution, em, row } = setup({});
    execution.list = async () => [row];
    const find = jest.spyOn(em, 'find');
    const controller = new ExecutionController(execution, tracker);
    const result = await controller.table('200', 'GBP/JPY');
    expect(result.rows).toEqual([]);
    expect(result.symbols).toEqual(['EUR/USD']);
    expect(await tracker.tracking([])).toEqual({});
    expect(find).not.toHaveBeenCalled();
  });

  it('registra fases rojo → verde en los dos modelos y guarda una muestra por minuto', async () => {
    const { row, tracker, phases, samples, mark } = setup({});
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    expect(row.trackingSince).toEqual(at(0));
    expect(Number(row.entrySpread)).toBeCloseTo(0.00007, 6);
    expect(phases.map((p) => [p.model, p.state, p.startedAt])).toEqual([
      ['capital', 'red', at(0)],
      ['pip1', 'red', at(0)],
    ]);
    expect(samples).toHaveLength(1);

    mark(1.1229, 1.12297, 0.17);
    await tracker.tick(at(8));
    const capital = phases.filter((p) => p.model === 'capital');
    expect(capital.map((p) => [p.seq, p.state])).toEqual([
      [1, 'red'],
      [2, 'green'],
    ]);
    expect(capital[0].endedAt).toEqual(at(8));
    expect(samples).toHaveLength(1);

    const summary = (
      await tracker.tracking([{ id: 3, trackingSince: at(0) }])
    )[3];
    expect(summary.models.capital.firstGreenAfterSec).toBe(8);
    expect(summary.live?.capital).toBe(0.17);
  });

  it('una posición vieja empieza a medirse desde que la ve el seguimiento', async () => {
    const { row, tracker, phases, mark } = setup({
      openedAt: new Date(at(0).getTime() - 3_600_000),
    });
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    expect(row.trackingSince).toEqual(at(5));
    expect(phases[0].startedAt).toEqual(at(5));
  });

  it('al cerrar en el panel termina las fases en la hora de cierre', async () => {
    const { row, tracker, phases, mark } = setup({});
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    row.status = 'closed';
    row.closedAt = at(20);
    await tracker.tick(at(23));
    expect(phases.every((p) => p.endedAt?.getTime() === at(20).getTime())).toBe(
      true,
    );
  });

  it('si el broker la cerró (SL), tras 3 lecturas sin verla deja de seguirla y la cierra', async () => {
    const { row, execution, tracker, phases, mark, setMarks } = setup({});
    mark(1.12327, 1.12334, -0.2);
    await tracker.tick(at(5));
    setMarks([]);
    await tracker.tick(at(8));
    await tracker.tick(at(11));
    expect(row.brokerGoneAt).toBeUndefined();
    await tracker.tick(at(14));
    expect(row.brokerGoneAt).toEqual(at(14));
    expect(phases.every((p) => p.endedAt?.getTime() === at(5).getTime())).toBe(
      true,
    );
    expect(execution.closeGoneFromBroker).toHaveBeenCalledTimes(1);
    expect(execution.closeGoneFromBroker).toHaveBeenCalledWith(row, at(14));
    expect(row.status).toBe('closed');
  });

  it('EUR/GBP convierte el modelo de 1 pip a USD con GBP/USD', async () => {
    const { tracker, mark } = setup(
      { symbol: 'EUR/GBP', direction: 'BUY', openPrice: 0.84245 },
      { 'GBP/USD': { bid: 1.3, offer: 1.3 } },
    );
    mark(0.84265, 0.84275, 0.26);
    await tracker.tick(at(5));
    const live = (await tracker.tracking([{ id: 3, trackingSince: at(0) }]))[3]
      .live!;
    expect(live.capital).toBe(0.26);
    expect(live.pip1).toBeCloseTo(0.26 + (0.0001 - 0.0001) * 1000 * 1.3, 4);
  });

  it('sin tasa de cambio no inventa el valor', async () => {
    const { tracker, phases, mark } = setup({
      symbol: 'EUR/GBP',
      direction: 'BUY',
    });
    mark(0.84265, 0.84275, 0.26);
    await tracker.tick(at(5));
    expect(phases).toHaveLength(0);
  });
});
