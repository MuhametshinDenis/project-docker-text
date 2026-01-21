import { Injectable, Inject, Logger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { REDIS_CLIENT } from '../redis/redis.constants';
import Redis from 'ioredis';
import { v4 as uuidv4 } from 'uuid';
import { AIRequestDto } from './dto/ai-request.dto';

@Injectable()
export class AIService {
  private readonly logger = new Logger(AIService.name);
  private readonly queueName: string;

  constructor(
    @Inject(REDIS_CLIENT) private readonly redis: Redis,
    private readonly configService: ConfigService,
  ) {
    this.queueName = this.configService.get<string>('redis.aiQueueName') || 'ai:queue';
  }

  async processRequest(request: AIRequestDto): Promise<any> {
    const requestId = uuidv4();
    
    const task = {
      id: requestId,
      task: request.task,
      input: request.input,
      options: request.options || {},
      timestamp: new Date().toISOString(),
    };

    try {
      // Отправляем задачу в Redis очередь (rpush для FIFO порядка)
      await this.redis.rpush(this.queueName, JSON.stringify(task));
      this.logger.log(`Task ${requestId} added to queue: ${this.queueName}`);

      // Сохраняем начальный статус задачи для отслеживания
      await this.redis.setex(
        `ai:task:${requestId}`,
        3600, // TTL 1 час
        JSON.stringify({ status: 'pending', requestId }),
      );

      // Проверяем Redis через небольшую задержку (на случай быстрой обработки)
      // Это позволяет вернуть результат сразу, если задача обработалась очень быстро
      await new Promise((resolve) => setTimeout(resolve, 100));
      
      // Проверяем статус задачи в Redis
      const statusData = await this.redis.get(`ai:task:${requestId}`);
      
      if (statusData) {
        try {
          const parsed = JSON.parse(statusData);
          // Если задача уже обработана, возвращаем результат
          if (parsed.status === 'completed' || parsed.status === 'error') {
            this.logger.log(`Task ${requestId} already processed, returning result`);
            return parsed;
          }
        } catch (parseError) {
          this.logger.warn(`Failed to parse status for ${requestId}, returning pending`);
        }
      }

      // Задача еще в обработке
      return {
        requestId,
        status: 'pending',
      };
    } catch (error) {
      this.logger.error(`Failed to add task to queue: ${error.message}`, error.stack);
      throw error;
    }
  }

  async getTaskStatus(requestId: string): Promise<any> {
    try {
      const key = `ai:task:${requestId}`;
      this.logger.debug(`Getting task status for ${requestId}, key: ${key}`);
      
      // Читаем данные из Redis
      const statusData = await this.redis.get(key);
      
      if (!statusData) {
        this.logger.warn(`Task ${requestId} not found in Redis`);
        return { status: 'not_found', requestId };
      }
      
      // Парсим JSON данные
      try {
        const parsed = JSON.parse(statusData);
        this.logger.debug(`Task ${requestId} status from Redis: ${parsed.status}`);
        
        // Возвращаем актуальный статус из Redis
        // Это может быть: 'pending', 'completed', 'error'
        return parsed;
      } catch (parseError) {
        this.logger.error(`Failed to parse task status for ${requestId}: ${parseError.message}`);
        this.logger.error(`Raw data (first 500 chars): ${statusData.substring(0, 500)}`);
        return {
          status: 'error',
          requestId,
          error: 'Failed to parse task status from Redis',
        };
      }
    } catch (error) {
      this.logger.error(`Failed to get task status: ${error.message}`, error.stack);
      throw error;
    }
  }

  async setTaskResult(requestId: string, result: any): Promise<void> {
    try {
      await this.redis.setex(
        `ai:task:${requestId}`,
        3600,
        JSON.stringify({ status: 'completed', requestId, result }),
      );
    } catch (error) {
      this.logger.error(`Failed to set task result: ${error.message}`, error.stack);
      throw error;
    }
  }
}
