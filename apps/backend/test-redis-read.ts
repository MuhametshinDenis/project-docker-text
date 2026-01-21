/**
 * Тестовый скрипт для проверки чтения из Redis
 * Запуск: npx ts-node test-redis-read.ts
 */
import Redis from 'ioredis';
import * as dotenv from 'dotenv';

dotenv.config({ path: './.env' });

async function testRedisRead() {
  const redis = new Redis({
    host: process.env.REDIS_HOST || 'localhost',
    port: parseInt(process.env.REDIS_PORT || '6379', 10),
    username: process.env.REDIS_USERNAME,
    password: process.env.REDIS_PASSWORD,
  });

  try {
    // Тестируем чтение существующего ключа
    const testKey = 'ai:task:d754547f-b70f-4423-acc4-e3ec1f89f839';
    console.log(`Reading from Redis key: ${testKey}`);
    
    const data = await redis.get(testKey);
    
    if (data) {
      console.log('✓ Data found in Redis');
      console.log(`  Type: ${typeof data}`);
      console.log(`  Length: ${data.length}`);
      console.log(`  Preview: ${data.substring(0, 200)}...`);
      
      try {
        const parsed = JSON.parse(data);
        console.log('✓ Successfully parsed JSON');
        console.log(`  Status: ${parsed.status}`);
        console.log(`  RequestId: ${parsed.requestId}`);
        if (parsed.result) {
          console.log(`  Result keys: ${Object.keys(parsed.result).join(', ')}`);
        }
      } catch (parseError) {
        console.error('✗ Failed to parse JSON:', parseError);
      }
    } else {
      console.log('✗ Data not found in Redis');
      
      // Проверяем все ключи с префиксом ai:task:
      const keys = await redis.keys('ai:task:*');
      console.log(`Found ${keys.length} keys with prefix 'ai:task:'`);
      if (keys.length > 0) {
        console.log('First 5 keys:');
        keys.slice(0, 5).forEach(key => console.log(`  - ${key}`));
      }
    }
    
    await redis.quit();
  } catch (error) {
    console.error('Error:', error);
    await redis.quit();
    process.exit(1);
  }
}

testRedisRead();
