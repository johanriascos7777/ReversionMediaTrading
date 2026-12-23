import { BadRequestException } from '@nestjs/common';
import { MAX_IMAGES } from './audit-files';
import {
  replyKinds,
  statuses,
  timeframes,
  type AuditReplyItem,
  type AuditStatus,
  type AuditTimeframe,
} from './operation-audit.entity';

export function parseReply(json: string): AuditReplyItem[] {
  let items: unknown;
  try {
    items = JSON.parse(json);
  } catch {
    throw new BadRequestException('Se esperaba una lista JSON de respuestas.');
  }
  if (!Array.isArray(items) || !items.length || items.length > 20)
    throw new BadRequestException('Se admiten entre 1 y 20 puntos.');

  return items.map((item: AuditReplyItem) => {
    if (
      !item ||
      !replyKinds.includes(item.kind) ||
      typeof item.text !== 'string' ||
      !item.text.trim() ||
      item.text.length > 500 ||
      /[\r\n]/.test(item.text)
    )
      throw new BadRequestException(
        'Usa una categoría válida y una línea de hasta 500 caracteres por punto.',
      );
    return { kind: item.kind, text: item.text.trim() };
  });
}

export interface AuditInput {
  status: AuditStatus;
  observations: string;
  revision: number;
  images: Array<{
    id?: string;
    note: string;
    timeframe?: AuditTimeframe | null;
  }>;
}

export function parseInput(json: string, fileCount: number): AuditInput {
  let data: AuditInput;
  try {
    data = JSON.parse(json) as AuditInput;
  } catch {
    throw new BadRequestException('Faltan los datos de la auditoría.');
  }
  if (
    !data ||
    !statuses.includes(data.status) ||
    typeof data.observations !== 'string' ||
    data.observations.length > 10000 ||
    !Number.isSafeInteger(data.revision) ||
    data.revision < 0 ||
    !Array.isArray(data.images) ||
    data.images.length > MAX_IMAGES
  ) {
    throw new BadRequestException(
      'Revisa el estado, las observaciones y el número de capturas.',
    );
  }
  const seen = new Set<string>();
  for (const image of data.images) {
    if (!image || typeof image.note !== 'string' || image.note.length > 5000) {
      throw new BadRequestException('La nota de la captura no es válida.');
    }
    if (image.timeframe != null && !timeframes.includes(image.timeframe)) {
      throw new BadRequestException('La temporalidad debe ser 15m, 5m o 1m.');
    }
    if (image.id !== undefined) {
      if (
        typeof image.id !== 'string' ||
        !/^[a-f0-9-]{36}$/.test(image.id) ||
        seen.has(image.id)
      ) {
        throw new BadRequestException(
          'La captura no es válida o está repetida.',
        );
      }
      seen.add(image.id);
    }
  }
  if (data.images.length - seen.size !== fileCount) {
    throw new BadRequestException('Las capturas no coinciden con sus notas.');
  }
  return data;
}
