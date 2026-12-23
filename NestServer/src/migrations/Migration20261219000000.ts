import { Migration } from '@mikro-orm/migrations';

export class Migration20261219000000 extends Migration {
  private async hasTimeframe() {
    const columns = await this.execute(
      "show columns from operation_audit_image like 'timeframe'",
    );
    return columns.length > 0;
  }

  async up(): Promise<void> {
    // En desarrollo, schema.update puede haber añadido la columna.
    if (!(await this.hasTimeframe()))
      this.addSql(
        'alter table operation_audit_image add column timeframe varchar(3) null',
      );
  }

  async down(): Promise<void> {
    if (!(await this.hasTimeframe())) return;
    const rows = await this.execute(
      'select 1 from operation_audit_image where timeframe is not null limit 1',
    );
    if (rows.length)
      throw new Error('No se puede revertir con temporalidades guardadas.');
    this.addSql('alter table operation_audit_image drop column timeframe');
  }
}
