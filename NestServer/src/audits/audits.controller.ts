import {
  Body,
  CanActivate,
  Controller,
  ExecutionContext,
  Get,
  Header,
  Injectable,
  Param,
  Put,
  StreamableFile,
  UploadedFiles,
  UseGuards,
  UseInterceptors,
} from '@nestjs/common';
import { FilesInterceptor } from '@nestjs/platform-express';
import { memoryStorage } from 'multer';
import type { Request } from 'express';
import { MAX_FILE, MAX_IMAGES } from './audit-files';
import { AuditsService } from './audits.service';

// El servidor de mercado permite CORS general. Las auditorías privadas solo admiten clientes locales.
@Injectable()
export class LocalAuditsGuard implements CanActivate {
  canActivate(context: ExecutionContext) {
    const req = context.switchToHttp().getRequest<Request>();
    const local = (host: string) =>
      ['localhost', '127.0.0.1', '::1', '[::1]'].includes(host);
    if (
      !local((req.socket.remoteAddress ?? '').replace(/^::ffff:/, '')) ||
      !local(req.hostname)
    )
      return false;
    const origin = req.get('origin');
    if (!origin)
      return req.method === 'GET' && req.get('sec-fetch-site') !== 'cross-site';
    try {
      const url = new URL(origin);
      return ['http:', 'https:'].includes(url.protocol) && local(url.hostname);
    } catch {
      return false;
    }
  }
}

@Controller('audits')
@UseGuards(LocalAuditsGuard)
export class AuditsController {
  constructor(private readonly service: AuditsService) {}

  @Get()
  @Header('Cache-Control', 'no-store')
  statuses() {
    return this.service.statuses();
  }

  @Get(':key')
  @Header('Cache-Control', 'no-store')
  async get(@Param('key') key: string) {
    return { audit: await this.service.get(key) };
  }

  @Get(':key/images/:id/:variant')
  @Header('Cache-Control', 'private, max-age=3600')
  @Header('X-Content-Type-Options', 'nosniff')
  async image(
    @Param('key') key: string,
    @Param('id') id: string,
    @Param('variant') variant: string,
  ) {
    return new StreamableFile(await this.service.image(key, id, variant), {
      type: 'image/webp',
    });
  }

  @Put(':key')
  @UseInterceptors(
    FilesInterceptor('images', MAX_IMAGES, {
      storage: memoryStorage(),
      limits: {
        files: MAX_IMAGES,
        fileSize: MAX_FILE,
        fields: 1,
        fieldSize: 256 * 1024,
      },
    }),
  )
  save(
    @Param('key') key: string,
    @Body('audit') audit: string,
    @UploadedFiles() files: Express.Multer.File[],
  ) {
    return this.service.save(
      key,
      audit,
      (files ?? []).map((file) => file.buffer),
    );
  }
}
