# Настройка переменных окружения для Frontend

## Создайте файл `.env.local` в корне `apps/frontend/`

```bash
NEXT_PUBLIC_BACKEND_URL=http://localhost:8080/api
```

## Или используйте `.env` файл:

```bash
NEXT_PUBLIC_BACKEND_URL=http://localhost:8080/api
```

## Важно:

- Переменные с префиксом `NEXT_PUBLIC_` доступны в браузере
- После изменения `.env.local` перезапустите dev сервер: `npm run dev`
- По умолчанию используется `http://localhost:8080/api` если переменная не установлена
