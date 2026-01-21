import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { ConsoleLogger, ValidationPipe } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import cookieParser from 'cookie-parser';

async function bootstrap() {
  const logger = new ConsoleLogger({
    prefix: 'Project Docker Text',
  });

  const app = await NestFactory.create(AppModule, {
    logger,
  });

  const config = app.get(ConfigService);
  const port = config.getOrThrow<number>('application.port');

  app.useGlobalPipes(
    new ValidationPipe({
      transform: true,
      whitelist: true,
    }),
  );

  app.use(cookieParser());

  app.enableCors({
    origin: config.get<string>('cors.origin') || 'http://localhost:3000',
    methods: config.get<string>('cors.methods') || 'GET,HEAD,PUT,PATCH,POST,DELETE,OPTIONS',
    preflightContinue: false,
    optionsSuccessStatus: 204,
    credentials: true,
    allowedHeaders: ['Content-Type', 'Authorization', 'Accept'],
  });

  app.setGlobalPrefix('api');

  await app.listen(port);
  logger.log(`Application running on port ${port}`);
}

bootstrap();
