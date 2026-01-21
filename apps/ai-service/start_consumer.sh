#!/bin/bash

# Скрипт для запуска Redis consumer
# Использование: ./start_consumer.sh

echo "Starting AI Service Redis Consumer..."
echo "Make sure Redis is running and accessible"

# Проверка переменных окружения
if [ -z "$REDIS_HOST" ]; then
    export REDIS_HOST=${REDIS_HOST:-localhost}
fi

if [ -z "$REDIS_PORT" ]; then
    export REDIS_PORT=${REDIS_PORT:-6379}
fi

if [ -z "$REDIS_AI_QUEUE_NAME" ]; then
    export REDIS_AI_QUEUE_NAME=${REDIS_AI_QUEUE_NAME:-ai:queue}
fi

echo "Redis configuration:"
echo "  Host: $REDIS_HOST"
echo "  Port: $REDIS_PORT"
echo "  Queue: $REDIS_AI_QUEUE_NAME"

# Запуск consumer
python -m app.consumer
