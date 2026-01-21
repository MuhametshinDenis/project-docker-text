"""
Скрипт для запуска Redis consumer
Запускается отдельно от FastAPI приложения
"""
import os
import sys
import logging
from app.services.redis_consumer import RedisConsumer

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Главная функция для запуска consumer"""
    try:
        consumer = RedisConsumer()
        logger.info("Redis consumer initialized")
        consumer.start()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
        if 'consumer' in locals():
            consumer.stop()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
