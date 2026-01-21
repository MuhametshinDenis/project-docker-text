# AI Service

ИИ-сервис обработки, анализа и генерации информации согласно технической спецификации.

## Быстрый старт

### 1. Установка зависимостей

```shell
pip install -r requirements.txt
```

**Примечание:** Для полной функциональности обработки документов (PDF, DOCX, XLSX) и OCR можно установить дополнительные библиотеки:
```shell
pip install python-docx PyPDF2 openpyxl beautifulsoup4 pandas pytesseract Pillow
```

### 2. Запуск сервиса

#### Локальный запуск (режим разработки)

**Запуск API сервера:**
```shell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Сервис будет доступен по адресу: `http://localhost:8000`

**Запуск Redis Consumer (для обработки задач из очереди):**

**Важно:** Consumer должен быть запущен для обработки задач из очереди!

```shell
# Способ 1: Через Python модуль
python -m app.consumer

# Способ 2: Через скрипт
./start_consumer.sh

# Способ 3: Автоматически с FastAPI (установите ENABLE_REDIS_CONSUMER=true)
ENABLE_REDIS_CONSUMER=true uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Consumer будет читать задачи из Redis очереди и обрабатывать их асинхронно.

**Проверка подключения к Redis:**
```shell
python check_redis.py
```

#### Запуск в продакшн режиме

**API сервер:**
```shell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Redis Consumer:**
```shell
python -m app.consumer
```

**Примечание:** В продакшене рекомендуется запускать consumer как отдельный сервис (например, через systemd или supervisor).

### 3. Проверка работы

Откройте в браузере: `http://localhost:8000/docs` для интерактивной документации API (Swagger UI)

Или `http://localhost:8000/redoc` для альтернативной документации (ReDoc)

## Использование API

### Основной эндпоинт

```
POST /ai/process
```

### Примеры запросов

#### 1. Анализ тональности

```json
{
  "task": "sentiment",
  "input": "I really like this product!",
  "options": {}
}
```

#### 2. Суммаризация текста

```json
{
  "task": "summarization",
  "input": "Длинный текст для суммаризации...",
  "options": {
    "type": "short",
    "max_length": 50,
    "min_length": 20
  }
}
```

#### 3. Классификация

```json
{
  "task": "classification",
  "input": "Текст для классификации",
  "options": {
    "type": "category"
  }
}
```

#### 4. Семантический анализ

```json
{
  "task": "semantic_analysis",
  "input": "Текст для анализа",
  "options": {
    "type": "topics"
  }
}
```

#### 5. Генерация ответа

```json
{
  "task": "generation",
  "input": "Что такое искусственный интеллект?",
  "options": {
    "type": "answer",
    "max_length": 100
  }
}
```

#### 6. Трансформация текста

```json
{
  "task": "transformation",
  "input": "Исходный текст",
  "options": {
    "type": "rephrase"
  }
}
```

#### 7. Поиск информации

```json
{
  "task": "search",
  "input": "поисковый запрос",
  "options": {
    "type": "semantic",
    "knowledge_base": ["документ 1", "документ 2"]
  }
}
```

#### 8. RAG (Retrieval-Augmented Generation)

```json
{
  "task": "rag",
  "input": "Вопрос по документам",
  "options": {
    "documents": ["Содержимое документа 1", "Содержимое документа 2"]
  }
}
```

#### 9. Структурированный вывод

```json
{
  "task": "structured_output",
  "input": "Текст для структурирования",
  "options": {
    "format": "json"
  }
}
```

### Структурированный ввод (документы, изображения)

```json
{
  "task": "summarization",
  "input": {
    "type": "document",
    "content": "Содержимое документа",
    "format": "pdf",
    "metadata": {}
  },
  "options": {}
}
```

## Поддерживаемые задачи

- `sentiment` - Анализ тональности и эмоций
- `summarization` - Суммаризация текста
- `classification` - Классификация и категоризация
- `semantic_analysis` - Семантический анализ
- `generation` - Генерация ответов
- `transformation` - Трансформация текста
- `search` - Поиск и извлечение информации
- `rag` - RAG (Retrieval-Augmented Generation)
- `structured_output` - Генерация структурированных данных

## Структура проекта

```
app/
├── api/              # API контроллеры
├── core/             # Ядро системы (роутер, интерпретатор, предобработка)
├── pipelines/        # Пайплайны обработки
├── schemas/          # Схемы данных
├── services/         # Сервисы (модели)
└── main.py           # Точка входа
```

## Переменные окружения

Для настройки можно использовать переменные окружения:

- `HOST` - Хост для запуска (по умолчанию: 0.0.0.0)
- `PORT` - Порт (по умолчанию: 8000)
- `WORKERS` - Количество воркеров (для продакшн)

### Настройка Redis (для consumer)

- `REDIS_HOST` - Хост Redis (по умолчанию: localhost)
- `REDIS_PORT` - Порт Redis (по умолчанию: 6379)
- `REDIS_USERNAME` - Имя пользователя Redis (опционально)
- `REDIS_PASSWORD` - Пароль Redis (опционально)
- `REDIS_URL` - URL подключения к Redis (альтернатива отдельным параметрам)
- `REDIS_AI_QUEUE_NAME` - Имя очереди для задач (по умолчанию: ai:queue)

## Архитектура

Сервис поддерживает два режима работы:

1. **Прямые HTTP запросы** - через эндпоинт `/ai/process` (для тестирования и прямых вызовов)
2. **Асинхронная обработка через Redis очередь** - backend отправляет задачи в Redis очередь, consumer обрабатывает их и сохраняет результаты обратно в Redis

## Тестирование

Примеры запросов находятся в файле `http/ai/process.http`

Можно использовать curl:

```bash
curl -X POST "http://localhost:8000/ai/process" \
  -H "Content-Type: application/json" \
  -d '{
    "task": "sentiment",
    "input": "I love this service!"
  }'
```

## Документация

После запуска сервиса доступна интерактивная документация:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
