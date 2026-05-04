# Веб-сервис управления расписанием спортивных секций

Учебный курсовой проект на Python, Django и Django REST Framework. Интерфейс сделан на Django templates и Bootstrap 5, API реализовано через DRF ViewSet и routers.

## Запуск

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Для PostgreSQL:

```bash
docker compose up -d
python manage.py migrate
python manage.py load_demo_data
python manage.py createsuperuser
python manage.py runserver
```

Для быстрого запуска на SQLite удалите или закомментируйте `DATABASE_URL` в `.env`, затем выполните те же команды с `migrate`.

## Страницы

- `/` — главная страница;
- `/sections/` — список секций;
- `/sections/<id>/` — карточка секции;
- `/sections/schedule/` — общее расписание;
- `/sections/sessions/<id>/` — детальная страница занятия;
- `/register/` — регистрация;
- `/accounts/login/` — вход;
- `/dashboard/` — личный кабинет пользователя или тренера;
- `/about/` — описание проекта;
- `/admin/` — Django admin.

## API

- `/api/sections/`
- `/api/sections/{id}/`
- `/api/sessions/`
- `/api/sessions/{id}/`
- `/api/enrollments/`
- `/api/enrollments/{id}/`
- `/api/me/`
- `/api/coach/sessions/`

Список секций и расписание доступны всем. Запись на занятие, просмотр личных записей и кабинет тренера требуют авторизации.

## Архитектура MVC/MTV

- `models.py` — модели предметной области и правила данных;
- `views.py` — обработка web-запросов и координация логики;
- `templates/` — HTML-представления;
- `serializers.py` и `ViewSet` — API-представление для фронтенда;
- `enrollments/services.py` — бизнес-логика записи и отмены записи.

## Демо-данные

```bash
python manage.py load_demo_data
```

Команда создаёт секции, тренеров, залы и занятия. Пароль демо-тренеров: `demo12345`.

## Тесты

```bash
python manage.py test
```
