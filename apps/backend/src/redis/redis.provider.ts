import { ConfigService } from '@nestjs/config';
import { createClient } from 'redis';
import { Provider } from '@nestjs/common/interfaces/modules/provider.interface';
import { REDIS_CLIENT } from './redis.constants';
import { Logger } from '@nestjs/common';
import Redis from 'ioredis';

export const redisProvider: Provider = {
  provide: REDIS_CLIENT,
  inject: [ConfigService],
  useFactory: async (configService: ConfigService) => {
    const logger = new Logger('Redis');
    const username = configService.getOrThrow<string>('redis.username');
    const password = configService.getOrThrow<string>('redis.password');
    const host = configService.getOrThrow<string>('redis.host');
    const port = configService.getOrThrow<number>('redis.port');

    return new Redis({
      username,
      password,
      host,
      port,
    });
  },
};
