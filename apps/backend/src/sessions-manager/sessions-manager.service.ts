import {
  Inject,
  Injectable,
  InternalServerErrorException,
} from '@nestjs/common';
import Redis from 'ioredis';
import { REDIS_CLIENT } from '../redis/redis.constants';
import { v4 as uuidv4 } from 'uuid';
import { UserResponse } from '../users/types/user-response.type';
import { ConfigService } from '@nestjs/config';
import { parseDuration } from '../libs/parse-duration';
import { SessionUser } from './types/session-user.type';

@Injectable()
export class SessionsManagerService {
  private readonly prefix: string;
  private readonly sessionAge: number;

  constructor(
    @Inject(REDIS_CLIENT) private readonly redisClient: Redis,
    private readonly configService: ConfigService,
  ) {
    this.prefix = this.configService.getOrThrow('session.prefix');
    this.sessionAge = parseDuration(
      this.configService.getOrThrow<string>('session.age'),
      's',
    );
  }

  public async create(user: SessionUser): Promise<string> {
    const sessionId = uuidv4();
    const sessionName = `${this.prefix}:${sessionId}`;

    await this.redisClient.set(
      sessionName,
      JSON.stringify(user),
      'EX',
      this.sessionAge,
    );

    return sessionId;
  }

  public async delete(sessionId: string) {
    const sessionName = `${this.prefix}:${sessionId}`;
    await this.redisClient.del(sessionName);
  }

  public async get(sessionId: string): Promise<SessionUser | null> {
    const sessionName = `${this.prefix}:${sessionId}`;
    const session = await this.redisClient.get(sessionName);

    if (session === null) {
      return null;
    }

    return JSON.parse(session);
  }
}
