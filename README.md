# Foodgram (Продуктовый помощник)

## 📖 Описание проекта
**Foodgram** — это веб-приложение, где пользователи могут делиться кулинарными рецептами, подписываться на других авторов, добавлять рецепты в избранное и формировать список покупок.
Проект помогает не только найти новые идеи для готовки, но и удобно планировать закупки продуктов: ингредиенты из выбранных рецептов автоматически суммируются, и их можно скачать в виде текстового файла.

### Основные возможности:
- Регистрация и аутентификация по токену (Djoser).
- Создание, редактирование и удаление своих рецептов.
- Фильтрация рецептов по тегам, автору, избранному и списку покупок.
- Подписка на авторов и просмотр их рецептов.
- Формирование и скачивание списка покупок (.txt).
- Админ-панель для управления пользователями, рецептами и ингредиентами.
- Работа с базой данных PostgreSQL.

## 🛠️ Использованные технологии
- Python 3.12
- Django
- Django REST Framework (DRF)
- Djoser
- PostgreSQL
- Docker и Docker Compose
- Nginx
- Gunicorn
- Flake8

## 🚀 Установка и запуск (локально)

1. Клонируйте репозиторий:
   git clone https://github.com/PavelSmirnov13/foodgram.git
   cd foodgram

2. Создайте файл `.env` в корне проекта. Пример переменных:
   SECRET_KEY=your_secret_key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   POSTGRES_DB=foodgram
   POSTGRES_USER=foodgram_user
   POSTGRES_PASSWORD=foodgram_password
   DB_HOST=db
   DB_PORT=5432

3. Запустите проект через Docker Compose:
   docker compose up -d --build

4. Выполните миграции и загрузите данные:
   docker compose exec backend python manage.py migrate
   docker compose exec backend python manage.py load_ingredients
   docker compose exec backend python manage.py load_tags
   docker compose exec backend python manage.py collectstatic --noinput

5. Создайте суперпользователя:
   docker compose exec backend python manage.py createsuperuser

6. Проект доступен по адресу: http://localhost:8000
   Админ-панель: http://localhost:8000/admin/

7. Получить токен:
   POST /api/auth/token/login/
   {
   "email": "user@example.com",
   "password": "..."
   }


## 🔗 Примеры запросов к API

1. Получить список рецептов:
   GET /api/recipes/?limit=6&tags=breakfast

2. Создать новый рецепт (требуется токен):
   POST /api/recipes/
   Authorization: Token <your_token>
   Content-Type: application/json

   {
     "tags": [1, 2],
     "ingredients": [
       {"id": 1, "amount": 100},
       {"id": 2, "amount": 50}
     ],
     "name": "Борщ",
     "image": "data:image/jpeg;base64,...",
     "text": "Описание рецепта...",
     "cooking_time": 60
   }

3. Добавить рецепт в избранное:
   POST /api/recipes/{id}/favorite/

4. Подписаться на автора:
   POST /api/users/{id}/subscribe/

5. Скачать список покупок:
   GET /api/recipes/download_shopping_cart/

## 👀 Как посмотреть проект

Сайт: http://51.250.4.176

Админ-панель: http://51.250.4.176/admin/
Логин администратора: Admin
Пароль администратора: <пароль из test.yaml>

Тестовый пользователь: chef1 / foodgram2025
## 👨‍💻 Автор
**Павел Смирнов** — https://github.com/PavelSmirnov13
---
*Проект выполнен в рамках обучения на Яндекс Практикуме.*