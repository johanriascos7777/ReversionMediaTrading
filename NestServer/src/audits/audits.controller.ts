import {
  Body,
  Controller,
  Get,
  Header,
  Param,
  Put,
  StreamableFile,
  UploadedFiles,
  UseGuards,
  UseInterceptors,
} from '@nestjs/common';
import { FilesInterceptor } from '@nestjs/platform-express';
import { memoryStorage } from 'multer';
import { LocalAuditsGuard } from './local-audits.guard';
import { MAX_FILE, MAX_IMAGES } from './audit-files';
import { AuditsService } from './audits.service';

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
