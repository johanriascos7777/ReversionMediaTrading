import {
  Entity,
  ManyToOne,
  PrimaryKey,
  Property,
  Unique,
} from '@mikro-orm/decorators/legacy';

export const statuses = ['correcta', 'observacion', 'peligrosa'] as const;
export type AuditStatus = (typeof statuses)[number];

// La fila de operación y su alerta comparten la misma identidad, incluso sin apertura.
@Entity({ tableName: 'operation_audit' })
export class OperationAudit {
  @PrimaryKey({ fieldName: 'audit_key', length: 32 })
  key!: string;

  @Property({ length: 20 })
  status!: AuditStatus;

  @Property({ type: 'text' })
  observations!: string;

  @Property({ type: 'integer' })
  revision = 1;

  @Property({ columnType: 'datetime(3)' })
  createdAt = new Date();

  @Property({ columnType: 'datetime(3)' })
  updatedAt = new Date();
}

@Entity({ tableName: 'operation_audit_image' })
@Unique({ properties: ['audit', 'sha256'] })
export class AuditImage {
  @PrimaryKey({ length: 36 })
  id!: string;

  @ManyToOne(() => OperationAudit, {
    mapToPk: true,
    fieldName: 'audit_key',
    deleteRule: 'cascade',
  })
  audit!: string;

  @Property({ length: 64 })
  sha256!: string;

  @Property({ type: 'text' })
  note!: string;

  @Property({ type: 'integer' })
  ordinal!: number;
}
