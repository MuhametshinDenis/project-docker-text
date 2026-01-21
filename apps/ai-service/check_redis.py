#!/usr/bin/env python3
"""
Скрипт для проверки подключения к Redis и состояния очереди
"""
import os
import sys
import json
import redis

def check_redis():
    """Проверяет подключение к Redis и состояние очереди"""
    try:
        # Создаем подключение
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
            
            print(f"Connecting to Redis at {host}:{port}...")
            client = redis.Redis(**connection_params)
        
        # Проверяем подключение
        client.ping()
        print("✓ Successfully connected to Redis")
        
        # Проверяем очередь
        queue_name = os.getenv('REDIS_AI_QUEUE_NAME', 'ai:queue')
        queue_length = client.llen(queue_name)
        print(f"✓ Queue '{queue_name}' exists, length: {queue_length}")
        
        if queue_length > 0:
            print(f"\n⚠️  Found {queue_length} task(s) in queue")
            # Показываем первую задачу (не удаляя её)
            first_task = client.lindex(queue_name, 0)
            if first_task:
                try:
                    task_data = json.loads(first_task)
                    print(f"   First task ID: {task_data.get('id', 'unknown')}")
                    print(f"   Task type: {task_data.get('task', 'unknown')}")
                except:
                    print(f"   First task (raw): {first_task[:100]}...")
        
        # Проверяем задачи в обработке
        print("\nChecking task statuses...")
        keys = client.keys('ai:task:*')
        if keys:
            print(f"✓ Found {len(keys)} task status(es) in Redis")
            for key in keys[:5]:  # Показываем первые 5
                status_data = client.get(key)
                if status_data:
                    try:
                        status = json.loads(status_data)
                        print(f"   {key}: {status.get('status', 'unknown')}")
                    except:
                        print(f"   {key}: {status_data[:50]}...")
        else:
            print("  No task statuses found")
        
        print("\n✓ Redis check completed successfully")
        return True
        
    except redis.ConnectionError as e:
        print(f"✗ Failed to connect to Redis: {e}")
        print("\nPlease check:")
        print("  1. Redis is running")
        print("  2. REDIS_HOST and REDIS_PORT are correct")
        print("  3. REDIS_USERNAME and REDIS_PASSWORD are set if required")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = check_redis()
    sys.exit(0 if success else 1)
