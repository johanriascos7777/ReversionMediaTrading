import { Migration } from '@mikro-orm/migrations';

export class Migration20261213000000 extends Migration {
  async up(): Promise<void> {
    const columns = await this.execute("show columns from execution_position like 'active_symbol'");
    if (!columns.length)
      this.addSql('alter table execution_position add column active_symbol varchar(20) null');

    const indexes = await this.execute("show index from execution_position where Column_name = 'active_symbol' and Non_unique = 0");
    if (!indexes.length)
      this.addSql('alter table execution_position add unique index execution_position_active_symbol_unique (active_symbol)');
  }
}
