import { Module } from '@nestjs/common';
import { AuthService } from './auth.service';
import { AuthController } from './auth.controller';
import { UsersModule } from '../users/users.module';
import { SessionsManagerModule } from '../sessions-manager/sessions-manager.module';
import { ConfigModule } from '@nestjs/config';

@Module({
  imports: [UsersModule, SessionsManagerModule, ConfigModule],
  controllers: [AuthController],
  providers: [AuthService],
})
export class AuthModule {}
