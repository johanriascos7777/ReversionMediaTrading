import { Module } from '@nestjs/common';
import { MikroOrmModule } from '@mikro-orm/nestjs';
import { AuditImage, OperationAudit } from './operation-audit.entity';
import { AuditsController } from './audits.controller';
import { LocalAuditsGuard } from './local-audits.guard';
import { AuditsService } from './audits.service';
import { AuditFiles } from './audit-files';

@Module({
  imports: [MikroOrmModule.forFeature([OperationAudit, AuditImage])],
  controllers: [AuditsController],
  providers: [AuditsService, AuditFiles, LocalAuditsGuard],
})
export class AuditsModule {}
