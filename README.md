# Сеть продажи электроники

REST API + админ-панель для управления иерархической сетью продажи электроники.

## О проекте

Реализована иерархическая структура сети из трёх уровней:

- Завод (уровень 0)
- Розничная сеть (уровень 1 или выше)
- Индивидуальный предприниматель (уровень 2 или выше)

Каждый узел сети имеет **ровно одного поставщика** (кроме заводов).  
Уровень определяется автоматически по цепочке поставщиков (не по названию).  
Запрещено создание циклических зависимостей поставщиков.

### Основные сущности

- **NetworkNode** — узел сети (завод / розница / ИП)
- **Product** — продукт, связанный с узлом сети

## Технологии

- Python 3.12
- Django 6.0
- Django REST Framework (DRF)
- PostgreSQL
- djangorestframework-simplejwt (JWT аутентификация)
- django-filter (фильтрация)
- drf-yasg (Swagger / OpenAPI документация)
- django-cors-headers (CORS)

## Установка и запуск

### 1. Клонируйте репозиторий

```bash
git clone <ваш-репозиторий>
cd <папка-проекта>
```
### 2. Установите зависимости (poetry)
```Bash
poetry install
```
### 3. Настройте .env файл
Создайте файл .env в корне проекта:
```env
SECRET_KEY=ваш_очень_длинный_секретный_ключ
DEBUG=True

DATABASE_NAME=electronics_db
DATABASE_USER=postgres
DATABASE_PASSWORD=ваш_пароль
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

### 4. Запустите PostgreSQL
Если используете docker:
```Bash
docker compose up -d
```
Или подключитесь к локальному PostgreSQL.

### 5. Примените миграции и создайте суперпользователя
```Bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. (Опционально) Загрузите тестовые данные
```Bash
python manage.py loaddata network/fixtures/initial_data.json
```
### 7. Запустите сервер
```Bash
python manage.py runserver
```

### Доступные адреса
```
http://127.0.0.1:8000/admin/,Админ-панель Django
http://127.0.0.1:8000/swagger/,Swagger UI (документация API)
http://127.0.0.1:8000/redoc/,ReDoc (альтернативная документация)
http://127.0.0.1:8000/api/nodes/,Список всех узлов сети (GET)
http://127.0.0.1:8000/api/nodes/create/,Создание узла (POST)
http://127.0.0.1:8000/api/nodes/<id>/,Детальная карточка узла (GET)
http://127.0.0.1:8000/api/nodes/<id>/update/,Обновление узла (PATCH)
http://127.0.0.1:8000/api/nodes/<id>/delete/,Удаление узла (DELETE)
http://127.0.0.1:8000/api/token/,Получение JWT токена (POST)
http://127.0.0.1:8000/api/token/refresh/,Обновление токена (POST)
```
### Основные возможности API

* Получение списка узлов сети с пагинацией
* Фильтрация по стране и городу
* ?country=Беларусь?city=Гомель?country=Беларусь&city=Минск
* Просмотр, создание, обновление и удаление узлов
* Запрещено изменять поле debt через API (read-only)
* Автоматический расчёт уровня иерархии
* Запрет создания циклических цепочек поставщиков
* JWT-аутентификация (только активные пользователи)
* Полная документация в Swagger + ReDoc