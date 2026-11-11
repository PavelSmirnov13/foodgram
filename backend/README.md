# Foodgram (Продуктовый помощник)

## 📖 Описание проекта
**Foodgram** — это веб-приложение, где пользователи могут делиться кулинарными рецептами, подписываться на других авторов, добавлять рецепты в избранное и формировать список покупок.
Проект помогает не только найти новые идеи для готовки, но и удобно планировать закупки продуктов: ингредиенты из выбранных рецептов автоматически суммируются, и их можно скачать в виде текстового файла.

### Основные возможности:
- Регистрация и аутентификация по токену (Djoser).
- Создание, редактирование и удаление своих рецептов (с загрузкой изображения в формате Base64).
- Фильтрация рецептов по тегам, автору, избранному и списку покупок.
- Подписка на авторов и просмотр их рецептов.
- Формирование и скачивание списка покупок (.txt) с автоматическим подсчетом ингредиентов.
- Админ-панель для управления пользователями, рецептами и ингредиентами.
- Работа с базой данных PostgreSQL.

## 🛠️ Использованные технологии
- **Python 3.12** — язык программирования.
- **Django** — веб-фреймворк.
- **Django REST Framework (DRF)** — создание RESTful API.
- **Djoser** — аутентификация и регистрация пользователей (Token-based auth).
- **PostgreSQL** — реляционная база данных.
- **Docker и Docker Compose** — контейнеризация проекта.
- **Nginx** — веб-сервер для раздачи статики и проксирования запросов.
- **Gunicorn** — WSGI-сервер для запуска Django.
- **Flake8** — линтер для проверки кода на соответствие PEP 8.

## 🚀 Установка и запуск (локально)

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/PavelSmirnov13/foodgram.git
   cd foodgram
Создайте файл .env в корне проекта на основе примера (или заполните вручную). Пример переменных:

env
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
POSTGRES_DB=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=foodgram_password
DB_HOST=db
DB_PORT=5432
Запустите проект через Docker Compose:

bash
docker compose up -d --build
Выполните миграции и загрузите данные:

bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py load_ingredients
docker compose exec backend python manage.py collectstatic --noinput
Создайте суперпользователя (для доступа в админку):

bash
docker compose exec backend python manage.py createsuperuser
Проект доступен по адресу: http://localhost:8000
Админ-панель: http://localhost:8000/admin/

🔗 Примеры запросов к API
1. Получить список рецептов (с пагинацией и фильтрацией)
http
GET /api/recipes/?limit=6&tags=breakfast
2. Создать новый рецепт (требуется токен авторизации)
http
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
  "text": "Подробное описание рецепта...",
  "cooking_time": 60
}
3. Добавить рецепт в избранное
http
POST /api/recipes/{id}/favorite/
Authorization: Token <your_token>
4. Подписаться на автора
http
POST /api/users/{id}/subscribe/
Authorization: Token <your_token>
5. Скачать список покупок (формируется из рецептов пользователя)
http
GET /api/recipes/download_shopping_cart/
Authorization: Token <your_token>
👨‍💻 Автор
Павел Смирнов — [GitHub](https://github.com/PavelSmirnov13)

Проект выполнен в рамках обучения на Яндекс Практикуме (специальность Python-разработчик).