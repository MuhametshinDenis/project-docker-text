import {
  Injectable,
  Logger,
  OnModuleDestroy,
  OnModuleInit,
} from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { PrismaPg } from '@prisma/adapter-pg';
import { PrismaClient } from './__generated__/client';

@Injectable()
export class PrismaService
  extends PrismaClient
  implements OnModuleInit, OnModuleDestroy
{
  private readonly logger = new Logger(PrismaService.name);

  constructor(configService: ConfigService) {
    const connectionString = configService.getOrThrow<string>('database.url');

    const adapter = new PrismaPg({
      connectionString,
    });

    super({ adapter });
  }

  public async onModuleInit() {
    try {
      await this.$connect();
      this.logger.log('Prisma connected successfully.');
    } catch (error) {
      this.logger.error('Failed to connect Prisma:', error.message);
      throw error;
    }
  }

  public async onModuleDestroy() {
    try {
      await this.$disconnect();
      this.logger.log('Prisma disconnected successfully.');
    } catch (error) {
      this.logger.error('Failed to disconnect Prisma:', error);
    }
  }
}
