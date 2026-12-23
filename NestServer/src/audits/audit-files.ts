import {
  BadRequestException,
  Injectable,
  Logger,
  NotFoundException,
} from '@nestjs/common';
import { createHash, randomUUID } from 'node:crypto';
import { mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { isAbsolute, join } from 'node:path';
import sharp from 'sharp';

export const MAX_FILE = 10 * 1024 * 1024;
export const MAX_IMAGES = 8;
export const digest = (data: Buffer) =>
  createHash('sha256').update(data).digest('hex');

@Injectable()
export class AuditFiles {
  private readonly root =
    process.env.AUDIT_STORAGE_DIR ||
    join(homedir(), 'ReversionMediaTrading-Storage', 'auditorias');
  private readonly logger = new Logger(AuditFiles.name);

  // Las rutas solo dependen de identificadores generados en el servidor.
  private directory(id: string) {
    if (!isAbsolute(this.root))
      throw new Error('AUDIT_STORAGE_DIR debe ser absoluta.');
    if (!/^[a-f0-9-]{36}$/.test(id)) throw new NotFoundException();
    return join(this.root, id.slice(0, 2), id.slice(2, 4), id);
  }

  async create(data: Buffer) {
    if (!data.length || data.length > MAX_FILE) {
      throw new BadRequestException(
        'La captura debe ocupar entre 1 byte y 10 MB.',
      );
    }
    let full: Buffer;
    let thumb: Buffer;
    try {
      const input = sharp(data, {
        limitInputPixels: 24000000,
        failOn: 'error',
      });
      const meta = await input.metadata();
      if (
        !['png', 'jpeg', 'webp'].includes(meta.format) ||
        (meta.pages ?? 1) !== 1
      ) {
        throw new Error('Formato no admitido');
      }
      full = await input.rotate().webp({ lossless: true }).toBuffer();
      thumb = await sharp(full)
        .resize({ width: 720, withoutEnlargement: true })
        .webp({ quality: 85 })
        .toBuffer();
    } catch {
      throw new BadRequestException(
        'Selecciona una captura PNG, JPEG o WebP válida de hasta 24 megapíxeles.',
      );
    }
    const id = randomUUID();
    const dir = this.directory(id);
    await mkdir(dir, { recursive: true, mode: 0o700 });
    try {
      await writeFile(join(dir, 'full.webp'), full, {
        flag: 'wx',
        mode: 0o600,
      });
      await writeFile(join(dir, 'thumb.webp'), thumb, {
        flag: 'wx',
        mode: 0o600,
      });
      return id;
    } catch (error) {
      await this.discard(id);
      throw error;
    }
  }

  pathFor(id: string, variant: string) {
    if (variant !== 'full' && variant !== 'thumb')
      throw new NotFoundException();
    return join(this.directory(id), variant + '.webp');
  }

  async read(id: string, variant: string) {
    return readFile(this.pathFor(id, variant)).catch(
      (err: NodeJS.ErrnoException) => {
        if (err.code === 'ENOENT')
          throw new NotFoundException(
            'No se encontró la captura en el disco local.',
          );
        throw err;
      },
    );
  }

  async discard(id: string) {
    await rm(this.directory(id), { recursive: true, force: true }).catch(() =>
      this.logger.warn('Quedó una imagen sin referencia en disco: ' + id),
    );
  }
}
