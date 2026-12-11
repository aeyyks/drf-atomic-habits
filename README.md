# Atomic Habits Tracker API

Бэкенд-часть SPA веб-приложения для трекинга полезных привычек по мотивам книги Джеймса Клира «Атомные привычки». Реализована на Django REST Framework с поддержкой отложенных задач (Celery + Redis) и рассылкой напоминаний в Telegram.

## Стек технологий
* Python 3.11+ / Django / Django REST Framework
* SimpleJWT (аутентификация по JWT-токенам)
* Celery + Redis (периодические задачи и рассылки)
* Telegram Bot API (отправка уведомлений)
* drf-spectacular (автогенерация документации Swagger / ReDoc)
* django-cors-headers (настройка CORS для фронтенда)

## Установка и запуск

1. **Клонируйте репозиторий и создайте виртуальное окружение:**
   ```bash
   git clone <ссылка_на_репозиторий>
   cd drf-atomic-habits
   python -m venv venv
   source venv/bin/activate  # для Windows: venv\Scripts\activate
   ```

2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Создайте файл `.env` в корне проекта** (по образцу `.env.example`) и заполните переменные окружения:
   ```env
   SECRET_KEY=your_django_secret_key
   DEBUG=True
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token
   CELERY_BROKER_URL=redis://localhost:6379/0
   CELERY_RESULT_BACKEND=redis://localhost:6379/0
   ```

4. **Примените миграции:**
   ```bash
   python manage.py migrate
   ```

5. **Запустите Redis, сервер Django, Celery Worker и Celery Beat** (в отдельных окнах терминала):
   ```bash
   # Терминал 1: Сервер API
   python manage.py runserver

   # Терминал 2: Celery Worker (для Windows добавьте флаг -P solo)
   celery -A config worker -l info

   # Терминал 3: Celery Beat (планировщик напоминаний)
   celery -A config beat -l info
   ```

## Эндпоинты и документация
После запуска сервера интерактивная документация доступна по адресам:
* **Swagger UI:** `http://127.0.0`
* **ReDoc:** `http://127.0.0`

Основные маршруты:
* `POST /api/users/register/` — регистрация пользователя
* `POST /api/users/login/` — получение JWT-токена
* `GET, POST /api/habits/` — список привычек текущего пользователя (пагинация по 5 шт.) и создание новой
* `GET, PATCH, DELETE /api/habits/{id}/` — просмотр, редактирование и удаление своей привычки
* `GET /api/habits/public/` — список публичных привычек (только чтение)

## Тестирование
Для запуска тестов и проверки покрытия выполните:
```bash
coverage run --source='.' manage.py test
coverage report -m
```
