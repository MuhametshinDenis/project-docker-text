import { Module } from '@nestjs/common';
import { PrismaModule } from './prisma/prisma.module';
import { ConfigModule } from '@nestjs/config';
import { UsersModule } from './users/users.module';
import { AuthModule } from './auth/auth.module';
import { RedisModule } from './redis/redis.module';
import { SessionsManagerModule } from './sessions-manager/sessions-manager.module';
import { AIModule } from './ai/ai.module';
import configuration from './common/config/configuration';

@Module({
  imports: [
    PrismaModule,
    ConfigModule.forRoot({
      isGlobal: true,
      load: [configuration],
      envFilePath: './../../.env',
    }),
    UsersModule,
    AuthModule,
    RedisModule,
    SessionsManagerModule,
    AIModule,
  ],
})
export class AppModule {}
