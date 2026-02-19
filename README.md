# EventDecor CRM

CRM-система для агентства декора "EventDecor".

## 📋 Описание

Комплексная CRM-система для управления декором на мероприятиях с следующими модулями:
- **CRM** — управление лидами и чатами
- **Task Tracker** — проекты и задачи
- **Документооборот** — генерация документов по шаблонам
- **Складской учет** — инвентарь и бронирование
- **Dashboard** — аналитика и отчёты

## 🌐 Деплой

### Render
📖 **Подробная пошаговая инструкция:** [DEPLOY_RENDER_STEP_BY_STEP.md](./DEPLOY_RENDER_STEP_BY_STEP.md)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/your-username/CRMevents)

### Краткий чек-лист
- [ ] Создать репозиторий на GitHub
- [ ] Подключить в Render Dashboard → New Blueprint
- [ ] Настроить Environment Variables
- [ ] Создать админа через API

## 🛠 Стек технологий

### Backend
- Python 3.11+ / FastAPI
- PostgreSQL 16
- SQLAlchemy 2.0 + Alembic
- JWT аутентификация

### Frontend
- Next.js 14 App Router
- TypeScript
- Tailwind CSS
- Shadcn UI компоненты

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd CRMevents
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте `.env` при необходимости.

### 3. Запуск через Docker

```bash
docker-compose up -d
```

Сервисы будут доступны по адресам:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **PostgreSQL:** localhost:5432

### 4. Создание первого пользователя (админа)

Откройте терминал backend-контейнера:

```bash
docker exec -it eventdecor_backend bash
python -c "
from app.db.database import SessionLocal
from app.models.models import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()
admin = User(
    name='Admin',
    email='admin@eventdecor.ru',
    password_hash=get_password_hash('admin123'),
    role=UserRole.admin
)
db.add(admin)
db.commit()
db.close()
print('Admin user created!')
"
exit
```

### 5. Вход в систему

- **Email:** admin@eventdecor.ru
- **Пароль:** admin123

## 📁 Структура проекта

```
CRMevents/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Config, security
│   │   ├── db/           # Database setup
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── deps/         # Dependencies
│   │   └── main.py       # Application entry
│   ├── alembic/          # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/          # Next.js pages
│   │   ├── components/   # React components
│   │   └── lib/          # Utilities, API client
│   └── package.json
└── docker-compose.yml
```

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/register` — Регистрация
- `POST /api/v1/auth/login` — Вход
- `GET /api/v1/auth/me` — Текущий пользователь

### Leads
- `GET /api/v1/leads` — Список лидов
- `POST /api/v1/leads` — Создать лид
- `GET /api/v1/leads/{id}` — Получить лид
- `PUT /api/v1/leads/{id}` — Обновить лид
- `DELETE /api/v1/leads/{id}` — Удалить лид

### Projects
- `GET /api/v1/projects` — Список проектов
- `POST /api/v1/projects` — Создать проект
- `GET /api/v1/projects/{id}` — Получить проект
- `PUT /api/v1/projects/{id}` — Обновить проект
- `DELETE /api/v1/projects/{id}` — Удалить проект

### Inventory
- `GET /api/v1/inventory/items` — Список инвентаря
- `POST /api/v1/inventory/items` — Создать item
- `POST /api/v1/inventory/check-availability` — Проверка доступности
- `GET /api/v1/inventory/projects/{id}/estimates` — Смета проекта

### Dashboard
- `GET /api/v1/dashboard/overview` — Обзор метрик
- `GET /api/v1/dashboard/managers` — Эффективность менеджеров
- `GET /api/v1/dashboard/tasks-overdue` — Просроченные задачи

## 🔧 Разработка

### Backend (локально)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt

# Запуск
uvicorn app.main:app --reload
```

### Frontend (локально)

```bash
cd frontend
npm install
npm run dev
```

## 📝 Миграции БД

```bash
cd backend

# Создать новую миграцию
alembic revision --autogenerate -m "Description"

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade -1
```

## 📊 План разработки

- [x] Этап 1: Foundation (БД, Backend, Auth)
- [ ] Этап 2: Core CRM & Projects
- [ ] Этап 3: Склад и логика
- [ ] Этап 4: Интеграции и Документы
- [ ] Этап 5: Dashboard и полировка

## 📄 Лицензия

MIT
