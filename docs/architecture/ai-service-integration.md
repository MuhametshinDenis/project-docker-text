# Интеграция AI Service через Redis очередь

## Архитектура

Приложение использует асинхронную обработку AI задач через Redis очередь:

```
Frontend/Apps → Backend (NestJS) → Redis Queue → AI Service (Consumer)
                                      ↓
                              Backend (Polling) ← Redis (Results)
```

## Поток данных

1. **Frontend/Apps** отправляет запрос на `/api/ai/process` в Backend
2. **Backend** создает задачу, добавляет её в Redis очередь и возвращает `requestId`
3. **AI Service Consumer** читает задачу из очереди и обрабатывает её
4. **AI Service Consumer** сохраняет результат обратно в Redis
5. **Frontend/Apps** может получить результат через polling на `/api/ai/status/:requestId`

## Использование

### Отправка задачи

```typescript
// Frontend/Apps
const response = await apiInstance.post('/ai/process', {
  task: 'sentiment',
  input: 'I love this product!',
  options: {}
});

// Response: { requestId: 'uuid', status: 'pending' }
const { requestId } = response.data;
```

### Получение результата (Polling)

```typescript
// Polling для получения результата
const getResult = async (requestId: string) => {
  const maxAttempts = 60; // 60 попыток
  const delay = 1000; // 1 секунда между попытками
  
  for (let i = 0; i < maxAttempts; i++) {
    const response = await apiInstance.get(`/ai/status/${requestId}`);
    const { status, result } = response.data;
    
    if (status === 'completed') {
      return result;
    }
    
    if (status === 'error') {
      throw new Error(response.data.error);
    }
    
    // Ждем перед следующей попыткой
    await new Promise(resolve => setTimeout(resolve, delay));
  }
  
  throw new Error('Timeout waiting for result');
};
```

## Настройка

### Backend (NestJS)

Переменные окружения:
- `REDIS_HOST` - хост Redis
- `REDIS_PORT` - порт Redis (по умолчанию: 6379)
- `REDIS_USERNAME` - имя пользователя Redis
- `REDIS_PASSWORD` - пароль Redis
- `REDIS_AI_QUEUE_NAME` - имя очереди (по умолчанию: `ai:queue`)

### AI Service

Переменные окружения:
- `REDIS_HOST` - хост Redis
- `REDIS_PORT` - порт Redis (по умолчанию: 6379)
- `REDIS_USERNAME` - имя пользователя Redis
- `REDIS_PASSWORD` - пароль Redis
- `REDIS_AI_QUEUE_NAME` - имя очереди (по умолчанию: `ai:queue`)

## Запуск

### Backend

```bash
cd apps/backend
npm run start:dev
```

### AI Service

**API сервер (опционально, для прямых запросов):**
```bash
cd apps/ai-service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Redis Consumer (обязательно):**
```bash
cd apps/ai-service
python -m app.consumer
```

## Формат задачи

```json
{
  "id": "uuid",
  "task": "sentiment",
  "input": "I love this product!",
  "options": {},
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

## Формат результата

```json
{
  "status": "completed",
  "requestId": "uuid",
  "result": {
    "sentiment": "positive",
    "confidence": 0.95
  }
}
```

## Обработка ошибок

Если при обработке задачи произошла ошибка, результат будет содержать:

```json
{
  "status": "error",
  "requestId": "uuid",
  "error": "Error message"
}
```

## Преимущества

1. **Асинхронность** - Backend не блокируется на обработке AI задач
2. **Масштабируемость** - Можно запустить несколько consumer'ов для параллельной обработки
3. **Надежность** - Задачи сохраняются в Redis, не теряются при перезапуске
4. **Мониторинг** - Можно отслеживать статус задач через Redis
