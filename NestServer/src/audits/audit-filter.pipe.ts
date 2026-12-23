import { BadRequestException, Injectable, PipeTransform } from '@nestjs/common';
import { EntityManager } from '@mikro-orm/mysql';
import { OperationAudit, statuses } from './operation-audit.entity';

export type AuditFilter = (key: string) => boolean;

@Injectable()
export class AuditFilterPipe implements PipeTransform {
  constructor(private readonly em: EntityManager) {}

  async transform(value: unknown): Promise<AuditFilter | undefined> {
    if (value === undefined || value === '') return undefined;
    const status = statuses.find((s) => s === value);
    if (!status && value !== 'sin_auditar')
      throw new BadRequestException('Estado de auditoría inválido.');

    const audits = await this.em
      .fork()
      .find(OperationAudit, status ? { status } : {}, { fields: ['key'] });
    const keys = new Set(audits.map((audit) => audit.key));
    return status ? (key) => keys.has(key) : (key) => !keys.has(key);
  }
}
