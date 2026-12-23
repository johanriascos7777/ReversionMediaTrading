import {
  BadRequestException,
  ConflictException,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
import { LockMode, UniqueConstraintViolationException } from '@mikro-orm/core';
import { EntityManager } from '@mikro-orm/mysql';
import { AlertLog } from '../alerts/alert-log.entity';
import { ExecutionPosition } from '../execution/execution-position.entity';
import { AuditFiles, digest } from './audit-files';
import { AuditImage, OperationAudit } from './operation-audit.entity';
import { parseInput, parseReply } from './audit-input';

const conflict = () =>
  new ConflictException(
    'La auditoría ya cambió. Vuelve a abrirla para ver la última versión.',
  );

function checkKey(key: string) {
  if (!/^(alert|op)-[1-9]\d{0,9}$/.test(key))
    throw new BadRequestException('Identificador de auditoría inválido.');
}

@Injectable()
export class AuditsService {
  constructor(
    private readonly em: EntityManager,
    private readonly files: AuditFiles,
  ) {}

  async statuses() {
    const rows = await this.em
      .fork()
      .find(OperationAudit, {}, { fields: ['key', 'status'] });
    return Object.fromEntries(rows.map((row) => [row.key, row.status]));
  }

  async get(key: string) {
    checkKey(key);
    const em = this.em.fork();
    const audit = await em.findOne(OperationAudit, { key });
    if (!audit) return null;
    const images = await em.find(
      AuditImage,
      { audit: key },
      { orderBy: { ordinal: 'asc' } },
    );
    return {
      key,
      status: audit.status,
      observations: audit.observations,
      reply: audit.reply ?? null,
      revision: audit.revision,
      images: images.map(({ id, note, timeframe, sha256 }) => ({
        id,
        note,
        timeframe,
        sha256,
      })),
    };
  }

  // Solo desde la herramienta local. La respuesta no invalida un borrador del trader.
  async saveReply(
    key: string,
    revision: number,
    version: number,
    json: string,
  ) {
    checkKey(key);
    const items = parseReply(json);
    return this.em.fork().transactional(async (tx) => {
      const audit = await tx.findOne(
        OperationAudit,
        { key },
        { lockMode: LockMode.PESSIMISTIC_WRITE },
      );
      if (!audit)
        throw new NotFoundException('La auditoría aún no se ha guardado.');
      if (
        audit.revision !== revision ||
        (audit.reply?.version ?? 0) !== version
      )
        throw conflict();
      audit.reply = { version: version + 1, items };
      audit.updatedAt = new Date();
      return { key, revision, reply: audit.reply };
    });
  }

  async image(key: string, id: string, variant: string) {
    checkKey(key);
    const stored = await this.em.fork().findOne(AuditImage, { audit: key, id });
    if (!stored) throw new NotFoundException();
    return this.files.read(stored.id, variant);
  }

  async save(key: string, json: string, uploads: Buffer[]) {
    checkKey(key);
    const data = parseInput(json, uploads.length);
    const em = this.em.fork();
    const [kind, number] = key.split('-');
    const id = Number(number);
    if (kind === 'alert') {
      if (!(await em.count(AlertLog, { id })))
        throw new NotFoundException('La alerta no existe.');
    } else {
      const op = await em.findOne(
        ExecutionPosition,
        { id },
        { fields: ['id', 'alertLogId'] },
      );
      if (!op) throw new NotFoundException('La operación no existe.');
      if (op.alertLogId != null)
        throw new ConflictException(
          'Esta operación se audita desde su alerta.',
        );
    }

    // Codificar antes de bloquear la fila. No reemplazar ficheros que ya estén en uso.
    const staged: string[] = [];
    const superseded: string[] = [];
    const next: AuditImage[] = [];
    try {
      const old = await em.find(AuditImage, { audit: key });
      const used = new Set<string>();
      let fileIndex = 0;
      for (const item of data.images) {
        const buffer = item.id ? null : uploads[fileIndex++];
        const hash = buffer ? digest(buffer) : undefined;
        const known = old.find((image) =>
          item.id ? image.id === item.id : hash === image.sha256,
        );
        if (!known && !buffer)
          throw new BadRequestException(
            'La captura no pertenece a esta auditoría.',
          );
        const sha256 = known?.sha256 ?? hash!;
        if (used.has(sha256))
          throw new BadRequestException(
            'Incluiste dos veces la misma captura.',
          );
        used.add(sha256);
        const imageId = known?.id ?? (await this.files.create(buffer!));
        if (!known) staged.push(imageId);
        next.push(
          Object.assign(new AuditImage(), {
            id: imageId,
            audit: key,
            ordinal: next.length,
            note: item.note,
            // Una edición desde un cliente anterior no debe borrar la etiqueta.
            timeframe:
              item.timeframe === undefined
                ? (known?.timeframe ?? null)
                : item.timeframe,
            sha256,
          }),
        );
      }

      await em.transactional(async (tx) => {
        let audit = await tx.findOne(
          OperationAudit,
          { key },
          { lockMode: LockMode.PESSIMISTIC_WRITE },
        );
        if ((audit?.revision ?? 0) !== data.revision) throw conflict();
        if (!audit) audit = Object.assign(new OperationAudit(), { key });
        audit.status = data.status;
        audit.observations = data.observations;
        audit.revision = data.revision + 1;
        audit.updatedAt = new Date();
        tx.persist(audit);
        await tx.flush();
        const current = await tx.find(AuditImage, { audit: key });
        for (const image of current) {
          const retained = next.find((i) => i.id === image.id);
          if (retained) {
            image.ordinal = retained.ordinal;
            image.note = retained.note;
            image.timeframe = retained.timeframe;
          } else {
            tx.remove(image);
            superseded.push(image.id);
          }
        }
        for (const image of next)
          if (staged.includes(image.id)) tx.persist(image);
      });
    } catch (error) {
      await Promise.all(staged.map((imageId) => this.files.discard(imageId)));
      if (error instanceof UniqueConstraintViolationException) throw conflict();
      throw error;
    }
    await Promise.all(superseded.map((imageId) => this.files.discard(imageId)));
    return { key, status: data.status, revision: data.revision + 1 };
  }
}
