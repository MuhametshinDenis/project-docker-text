import os
import json
import logging
import redis
from typing import Optional
from app.core.router import route_task
from app.schemas.ai_request import AIRequest

logger = logging.getLogger(__name__)


class RedisConsumer:
    """Consumer для обработки задач из Redis очереди"""
    
    def __init__(self):
        self.redis_client = self._create_redis_client()
        self.queue_name = os.getenv('REDIS_AI_QUEUE_NAME', 'ai:queue')
        self.running = False
    
    def _create_redis_client(self) -> redis.Redis:
        """Создает подключение к Redis"""
        try:
            # Поддержка как обычного redis, так и ioredis формата URL
            redis_url = os.getenv('REDIS_URL')
            if redis_url:
                return redis.from_url(redis_url, decode_responses=True)
            
            # Или используем отдельные параметры
            host = os.getenv('REDIS_HOST', 'localhost')
            port = int(os.getenv('REDIS_PORT', '6379'))
            username = os.getenv('REDIS_USERNAME') or None
            password = os.getenv('REDIS_PASSWORD') or None
            
            # Создаем параметры подключения
            connection_params = {
                'host': host,
                'port': port,
                'decode_responses': True,
            }
            
            # Добавляем username и password только если они заданы
            if username:
                connection_params['username'] = username
            if password:
                connection_params['password'] = password
            
            logger.info(f"Connecting to Redis at {host}:{port}")
            return redis.Redis(**connection_params)
        except Exception as e:
            logger.error(f"Failed to create Redis client: {e}")
            raise
    
    def process_task(self, task_data: dict) -> dict:
        """Обрабатывает одну задачу"""
        try:
            request_id = task_data.get('id')
            logger.info(f"Processing task {request_id}")
            
            # Создаем AIRequest из данных задачи
            ai_request = AIRequest(
                task=task_data.get('task'),
                input=task_data.get('input'),
                options=task_data.get('options', {})
            )
            
            # Обрабатываем задачу через роутер
            result = route_task(ai_request)
            
            # Сохраняем результат в Redis для backend
            result_key = f'ai:task:{request_id}'
            result_data = {
                'status': 'completed',
                'requestId': request_id,
                'result': result
            }
            
            # Сериализуем данные в JSON
            result_json = json.dumps(result_data, ensure_ascii=False)
            logger.debug(f"Saving result to Redis key: {result_key}")
            logger.debug(f"Result JSON length: {len(result_json)}")
            
            # Сохраняем в Redis
            try:
                self.redis_client.setex(
                    result_key,
                    3600,  # TTL 1 час
                    result_json
                )
                logger.debug(f"Successfully called setex for {result_key}")
            except Exception as save_error:
                logger.error(f"Error calling setex: {save_error}", exc_info=True)
                raise
            
            # Проверяем, что данные сохранились (небольшая задержка для гарантии)
            import time
            time.sleep(0.1)
            
            saved_data = self.redis_client.get(result_key)
            if saved_data:
                logger.info(f"Task {request_id} completed successfully and saved to Redis")
                logger.debug(f"Saved data preview: {saved_data[:200]}...")
                # Проверяем, что можем распарсить
                try:
                    parsed_check = json.loads(saved_data)
                    logger.debug(f"Verified: saved data is valid JSON, status: {parsed_check.get('status')}")
                except Exception as parse_check_error:
                    logger.error(f"Saved data is not valid JSON: {parse_check_error}")
            else:
                logger.error(f"Failed to save task {request_id} result to Redis - data not found after save")
            
            return result_data
            
        except Exception as e:
            logger.error(f"Error processing task {task_data.get('id', 'unknown')}: {e}", exc_info=True)
            
            # Сохраняем ошибку в Redis
            request_id = task_data.get('id')
            if request_id:
                error_key = f'ai:task:{request_id}'
                error_data = {
                    'status': 'error',
                    'requestId': request_id,
                    'error': str(e)
                }
                try:
                    self.redis_client.setex(
                        error_key,
                        3600,
                        json.dumps(error_data)
                    )
                except:
                    pass
            
            raise
    
    def start(self):
        """Запускает consumer для обработки задач из очереди"""
        self.running = True
        logger.info(f"Starting Redis consumer for queue: {self.queue_name}")
        
        # Проверяем подключение к Redis
        try:
            self.redis_client.ping()
            logger.info("Successfully connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
        
        while self.running:
            try:
                # Блокирующее чтение из очереди (таймаут 5 секунд)
                task_json = self.redis_client.brpop(self.queue_name, timeout=5)
                
                if task_json:
                    _, task_data_str = task_json
                    task_data = json.loads(task_data_str)
                    logger.info(f"Received task from queue: {task_data.get('id', 'unknown')}")
                    self.process_task(task_data)
                else:
                    # Таймаут - это нормально, просто продолжаем цикл
                    pass
                    
            except redis.ConnectionError as e:
                logger.error(f"Redis connection error: {e}")
                logger.info("Retrying in 5 seconds...")
                import time
                time.sleep(5)
                # Пытаемся переподключиться
                try:
                    self.redis_client = self._create_redis_client()
                except Exception as reconnect_error:
                    logger.error(f"Failed to reconnect: {reconnect_error}")
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse task JSON: {e}")
            except Exception as e:
                logger.error(f"Unexpected error in consumer: {e}", exc_info=True)
                import time
                time.sleep(1)
    
    def stop(self):
        """Останавливает consumer"""
        logger.info("Stopping Redis consumer")
        self.running = False
