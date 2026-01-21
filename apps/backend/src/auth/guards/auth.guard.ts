import {
  CanActivate,
  ExecutionContext,
  Injectable,
  UnauthorizedException,
} from '@nestjs/common';
import { type Request } from 'express';
import { SessionsManagerService } from '../../sessions-manager/sessions-manager.service';
import { ConfigService } from '@nestjs/config';

@Injectable()
export class AuthGuard implements CanActivate {
  private readonly prefix: string;

  constructor(
    private readonly sessionsManagerService: SessionsManagerService,
    private readonly configService: ConfigService,
  ) {
    this.prefix = this.configService.getOrThrow('session.prefix');
  }

  public async canActivate(context: ExecutionContext): Promise<boolean> {
    const request = context.switchToHttp().getRequest<Request>();
    const sessionToken = this.extractSessionToken(request);

    if (!sessionToken) {
      throw new UnauthorizedException(`User is not authenticated.`);
    }

    await this.setUserDetails(request, sessionToken);

    return true;
  }

  public extractSessionToken(request: Request): string | null {
    return request.cookies[this.prefix] ?? null;
  }

  public async setUserDetails(
    request: Request,
    sessionToken: string,
  ): Promise<void> {
    const user = await this.sessionsManagerService.get(sessionToken);

    if (!user) {
      throw new UnauthorizedException(`User is not authenticated`);
    }

    request.user = user;
  }
}
