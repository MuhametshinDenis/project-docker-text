# Быстрый старт: AI Service через Redis очередь

## Проверка работы системы

### 1. Убедитесь, что все сервисы запущены

**Backend (NestJS):**
```bash
cd apps/backend
npm run start:dev
```
Должен быть доступен на `http://localhost:8080`

**Redis:**
```bash
# Через docker-compose
cd infra/docker
docker-compose up -d redis
```

**AI Service Consumer (ОБЯЗАТЕЛЬНО!):**
```bash
cd apps/ai-service

# Проверьте подключение к Redis сначала
python check_redis.py

# Запустите consumer
python -m app.consumer

# Или используйте скрипт
./start_consumer.sh
```

**⚠️ ВАЖНО:** Если consumer не запущен, задачи будут оставаться в очереди со статусом "pending" и не будут обрабатываться!

### 2. Отправьте тестовый запрос

Используйте файл `apps/ai-service/http/ai/process.http` или curl:

```bash
curl -X POST "http://localhost:8080/api/v1/ai/process" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "sentiment",
    "input": "I really like this product!",
    "options": {}
  }'
```

**Ожидаемый ответ:**
```json
{
  "requestId": "uuid-here",
  "status": "pending"
}
```

### 3. Получите результат (Polling)

Используйте `requestId` из предыдущего ответа:

```bash
curl "http://localhost:8080/api/v1/ai/status/{requestId}"
```

**Ожидаемый ответ (когда задача обработана):**
```json
{
  "status": "completed",
  "requestId": "uuid-here",
  "result": {
    "sentiment": "positive",
    "confidence": 0.95
  }
}
```

### 4. Проверка логов

**Backend логи:**
Должны показывать:
```
[AI Service] Task {requestId} added to queue: ai:queue
```

**AI Service Consumer логи:**
Должны показывать:
```
Processing task {requestId}
Task {requestId} completed successfully
```

## Устранение проблем

### Задача не обрабатывается

1. **Проверьте, что consumer запущен:**
   ```bash
   ps aux | grep "app.consumer"
   ```

2. **Проверьте подключение к Redis:**
   ```bash
   redis-cli ping
   ```

3. **Проверьте очередь:**
   ```bash
   redis-cli LLEN ai:queue
   ```

4. **Проверьте переменные окружения:**
   - `REDIS_HOST`
   - `REDIS_PORT`
   - `REDIS_USERNAME` (если требуется)
   - `REDIS_PASSWORD` (если требуется)
   - `REDIS_AI_QUEUE_NAME` (по умолчанию: `ai:queue`)

### Результат не возвращается

1. **Проверьте статус задачи:**
   ```bash
   redis-cli GET "ai:task:{requestId}"
   ```

2. **Проверьте логи consumer на наличие ошибок**

3. **Убедитесь, что TTL не истек (по умолчанию 1 час)**

## Переменные окружения

### Backend (.env)
```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_USERNAME=  # опционально
REDIS_PASSWORD=  # опционально
REDIS_AI_QUEUE_NAME=ai:queue  # опционально
```

### AI Service
```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_USERNAME=  # опционально
REDIS_PASSWORD=  # опционально
REDIS_AI_QUEUE_NAME=ai:queue  # опционально
```

## Пример использования в коде

```typescript
// Frontend/Apps
const response = await apiInstance.post('/v1/ai/process', {
  task: 'sentiment',
  input: 'I love this service!',
  options: {}
});

const { requestId } = response.data;

// Polling для получения результата
const getResult = async () => {
  for (let i = 0; i < 60; i++) {
    const statusResponse = await apiInstance.get(`/v1/ai/status/${requestId}`);
    const { status, result } = statusResponse.data;
    
    if (status === 'completed') {
      return result;
    }
    
    if (status === 'error') {
      throw new Error(statusResponse.data.error);
    }
    
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  
  throw new Error('Timeout');
};

const result = await getResult();
console.log(result);
```
