import { Migration } from '@mikro-orm/migrations';

// Solo tablas de auditoría. El modo de desarrollo puede haber creado las mismas entidades.
export class Migration20261215000000 extends Migration {
  up(): void {
    this.addSql(`create table if not exists operation_audit (
      audit_key varchar(32) not null primary key,
      status varchar(20) not null,
      observations text not null,
      revision int not null default 1,
      created_at datetime(3) not null,
      updated_at datetime(3) not null
    ) default character set utf8mb4 engine = InnoDB`);

    this.addSql(`create table if not exists operation_audit_image (
      id varchar(36) not null primary key,
      audit_key varchar(32) not null,
      sha256 varchar(64) not null,
      note text not null,
      ordinal int not null,
      index operation_audit_image_audit_key_index (audit_key),
      unique key operation_audit_image_audit_key_sha256_unique (audit_key, sha256),
      constraint operation_audit_image_audit_key_foreign foreign key (audit_key)
        references operation_audit (audit_key) on delete cascade
    ) default character set utf8mb4 engine = InnoDB`);
  }

  async down(): Promise<void> {
    const rows = await this.execute('select 1 from operation_audit limit 1');
    if (rows.length)
      throw new Error(
        'Se conservan las auditorías. No se puede revertir con datos.',
      );
    this.addSql('drop table operation_audit_image');
    this.addSql('drop table operation_audit');
  }
}
