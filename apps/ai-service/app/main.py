import os
import threading
import logging
from fastapi import FastAPI
from app.api.ai_controller import router as ai_router

logger = logging.getLogger(__name__)

app = FastAPI()
app.include_router(ai_router)

# Запуск Redis consumer в фоновом потоке, если включено
if os.getenv('ENABLE_REDIS_CONSUMER', 'false').lower() == 'true':
    def start_consumer():
        """Запускает Redis consumer в фоновом потоке"""
        try:
            from app.services.redis_consumer import RedisConsumer
            consumer = RedisConsumer()
            logger.info("Starting Redis consumer in background thread")
            consumer.start()
        except Exception as e:
            logger.error(f"Failed to start Redis consumer: {e}", exc_info=True)
    
    # Запускаем consumer в отдельном потоке
    consumer_thread = threading.Thread(target=start_consumer, daemon=True)
    consumer_thread.start()
    logger.info("Redis consumer thread started")
