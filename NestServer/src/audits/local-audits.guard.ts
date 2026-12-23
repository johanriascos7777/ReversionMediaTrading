import { CanActivate, ExecutionContext, Injectable } from '@nestjs/common';
import type { Request } from 'express';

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

// Un filtro revela el estado privado aunque la respuesta solo contenga operaciones.
@Injectable()
export class LocalAuditFilterGuard extends LocalAuditsGuard {
  canActivate(context: ExecutionContext) {
    const { query } = context.switchToHttp().getRequest<Request>();
    return query.auditStatus === undefined || super.canActivate(context);
  }
}
