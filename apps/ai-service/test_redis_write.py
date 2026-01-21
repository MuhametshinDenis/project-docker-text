#!/usr/bin/env python3
"""
Тестовый скрипт для проверки записи и чтения из Redis
"""
import os
import json
import redis

def test_redis():
    """Тестирует запись и чтение из Redis"""
    try:
        # Создаем подключение (как в consumer)
        redis_url = os.getenv('REDIS_URL')
        if redis_url:
            client = redis.from_url(redis_url, decode_responses=True)
        else:
            host = os.getenv('REDIS_HOST', 'localhost')
            port = int(os.getenv('REDIS_PORT', '6379'))
            username = os.getenv('REDIS_USERNAME') or None
            password = os.getenv('REDIS_PASSWORD') or None
            
            connection_params = {
                'host': host,
                'port': port,
                'decode_responses': True,
            }
            
            if username:
                connection_params['username'] = username
            if password:
                connection_params['password'] = password
            
            client = redis.Redis(**connection_params)
        
        # Тестируем запись
        test_key = 'ai:task:test-123'
        test_data = {
            'status': 'completed',
            'requestId': 'test-123',
            'result': {'test': 'data'}
        }
        
        result_json = json.dumps(test_data, ensure_ascii=False)
        client.setex(test_key, 3600, result_json)
        print(f"✓ Written to Redis: {test_key}")
        print(f"  Data: {result_json[:100]}...")
        
        # Тестируем чтение
        saved_data = client.get(test_key)
        if saved_data:
            print(f"✓ Read from Redis: {test_key}")
            print(f"  Data: {saved_data[:100]}...")
            parsed = json.loads(saved_data)
            print(f"✓ Parsed JSON: {parsed['status']}")
        else:
            print(f"✗ Failed to read from Redis: {test_key}")
        
        # Очищаем тестовый ключ
        client.delete(test_key)
        print("✓ Test completed")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_redis()
