import { Migration } from '@mikro-orm/migrations';

export class Migration20261219010000 extends Migration {
  async up(): Promise<void> {
    const columns = await this.execute(
      "show columns from operation_audit like 'reply'",
    );
    if (!columns.length)
      this.addSql('alter table operation_audit add column reply json null');
  }

  async down(): Promise<void> {
    const rows = await this.execute(
      'select 1 from operation_audit where reply is not null limit 1',
    );
    if (rows.length)
      throw new Error('No se puede revertir con respuestas guardadas.');
    this.addSql('alter table operation_audit drop column reply');
  }
}
