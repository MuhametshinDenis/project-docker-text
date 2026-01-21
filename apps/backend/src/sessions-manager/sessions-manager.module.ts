import { Global, Module } from '@nestjs/common';
import { SessionsManagerService } from './sessions-manager.service';
import { RedisModule } from '../redis/redis.module';
import { ConfigModule } from '@nestjs/config';

@Global()
@Module({
  imports: [RedisModule, ConfigModule],
  providers: [SessionsManagerService],
  exports: [SessionsManagerService],
})
export class SessionsManagerModule {}
