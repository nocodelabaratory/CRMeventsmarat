# 📘 Полная инструкция по деплою EventDecor CRM на Render

## 📋 Содержание

1. [Подготовка репозитория](#1-подготовка-репозитория)
2. [Создание аккаунта Render](#2-создание-аккаунта-render)
3. [Деплой через Blueprint (автоматически)](#3-деплой-через-blueprint-автоматически)
4. [Ручной деплой (пошагово)](#4-ручной-деплой-пошагово)
5. [Настройка базы данных](#5-настройка-базы-данных)
6. [Создание администратора](#6-создание-администратора)
7. [Проверка работы](#7-проверка-работы)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Подготовка репозитория

### 1.1. Инициализация Git (если ещё не сделано)

```bash
cd /Users/a3/Downloads/CRMevents

# Инициализация репозитория
git init

# Добавление всех файлов
git add .

# Первый коммит
git commit -m "Initial commit: EventDecor CRM"
```

### 1.2. Создание репозитория на GitHub

1. Зайдите на https://github.com/new
2. Введите имя репозитория: `CRMevents`
3. Выберите **Public** или **Private**
4. **Не ставьте** галочки "Add README" и ".gitignore"
5. Нажмите **Create repository**

### 1.3. Пуш в GitHub

```bash
# Замените YOUR_USERNAME на ваш логин GitHub
git remote add origin https://github.com/YOUR_USERNAME/CRMevents.git

# Переименуйте ветку в main
git branch -M main

# Отправьте код
git push -u origin main
```

### 1.4. Проверка .gitignore

Убедитесь, что файлы `.env` и чувствительные данные **не попали** в репозиторий:

```bash
git status
```

В выводе не должно быть `.env`, `venv/`, `node_modules/`.

---

## 2. Создание аккаунта Render

### 2.1. Регистрация

1. Перейдите на https://render.com/
2. Нажмите **Get Started for Free**
3. Выберите способ регистрации:
   - **GitHub** (рекомендуется) — быстрый доступ к репозиториям
   - **Email** — классическая регистрация
4. Подтвердите email (если регистрировались по почте)

### 2.2. Выбор тарифа

Для начала подойдёт **Free** тариф для тестирования:
- 750 часов/мес бесплатно
- Web Service: 1 инстанс
- Database: 90 дней бесплатно (потом $7/мес)

**Production тарифы (Starter):**
- Backend: $7/мес
- Frontend: $7/мес  
- Database: $7/мес
- **Итого: ~$21/мес**

---

## 3. Деплой через Blueprint (автоматически)

### 3.1. Создание Blueprint

1. В [Render Dashboard](https://dashboard.render.com/) нажмите **New +**
2. Выберите **Blueprint**
3. Нажмите **Connect repository**
4. Выберите ваш репозиторий `CRMevents`
5. Разрешите доступ к репозиторию

### 3.2. Настройка Blueprint

Render автоматически прочитает файл `render.yaml` и предложит создать:

- ✅ **eventdecor-backend** (Web Service)
- ✅ **eventdecor-frontend** (Web Service)
- ✅ **eventdecor-db** (PostgreSQL)

### 3.3. Проверка настроек

#### Backend настройки:
| Параметр | Значение |
|----------|----------|
| Name | eventdecor-backend |
| Region | Frankfurt (Германия) |
| Branch | main |
| Root Directory | backend |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

#### Frontend настройки:
| Параметр | Значение |
|----------|----------|
| Name | eventdecor-frontend |
| Region | Frankfurt (Германия) |
| Branch | main |
| Root Directory | frontend |
| Build Command | `npm install && npm run build` |
| Start Command | `npm run start` |

### 3.4. Запуск деплоя

1. Нажмите **Apply**
2. Render начнёт создание сервисов (2-5 минут)
3. Следите за прогрессом в **Logs**

### 3.5. Настройка переменных окружения

#### Backend Environment Variables:

В Dashboard → eventdecor-backend → Environment:

```bash
# Добавить вручную:
SECRET_KEY=your-super-secret-production-key-change-this-now
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
BACKEND_CORS_ORIGINS=https://eventdecor-frontend.onrender.com
```

> ⚠️ **Важно:** `SECRET_KEY` должен быть уникальной случайной строкой!
> 
> Сгенерируйте: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

#### Frontend Environment Variables:

В Dashboard → eventdecor-frontend → Environment:

```bash
# Добавить вручную:
NEXT_PUBLIC_API_URL=https://eventdecor-backend.onrender.com/api/v1
```

> ⚠️ **Важно:** Замените `eventdecor-backend` на реальное имя вашего сервиса!

---

## 4. Ручной деплой (пошагово)

Если Blueprint не сработал, создайте сервисы вручную:

### 4.1. Создание базы данных

1. В Dashboard нажмите **New +** → **PostgreSQL**
2. Заполните:
   - **Name:** `eventdecor-db`
   - **Region:** Frankfurt
   - **Database Name:** `eventdecor`
   - **User:** `eventdecor`
   - **Plan:** Starter ($7/мес) или Free (90 дней)
3. Нажмите **Create Database**
4. Сохраните **Internal Database URL** (понадобится для backend)

### 4.2. Создание Backend

1. В Dashboard нажмите **New +** → **Web Service**
2. Выберите репозиторий `CRMevents`
3. Заполните настройки:

| Поле | Значение |
|------|----------|
| Name | eventdecor-backend |
| Region | Frankfurt |
| Branch | main |
| Root Directory | backend |
| Environment | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | Starter |

4. **Environment Variables** → Add Environment Variable:

```
DATABASE_URL=<вставьте Internal Database URL из шага 4.1>
SECRET_KEY=your-super-secret-production-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
BACKEND_CORS_ORIGINS=https://eventdecor-frontend.onrender.com
```

5. Нажмите **Create Web Service**
6. Дождитесь завершения деплоя (2-3 минуты)
7. Скопируйте URL сервиса (например: `https://eventdecor-backend-xyz.onrender.com`)

### 4.3. Создание Frontend

1. В Dashboard нажмите **New +** → **Web Service**
2. Выберите репозиторий `CRMevents`
3. Заполните настройки:

| Поле | Значение |
|------|----------|
| Name | eventdecor-frontend |
| Region | Frankfurt |
| Branch | main |
| Root Directory | frontend |
| Environment | Node |
| Build Command | `npm install && npm run build` |
| Start Command | `npm run start` |
| Instance Type | Starter |

4. **Environment Variables** → Add Environment Variable:

```
NODE_VERSION=20.0.0
NEXT_PUBLIC_API_URL=https://<ваш-backend-url>.onrender.com/api/v1
```

5. Нажмите **Create Web Service**
6. Дождитесь завершения деплоя (1-2 минуты)

---

## 5. Настройка базы данных

### 5.1. Автоматические миграции

При каждом старте backend автоматически применяет миграции Alembic.

Проверьте логи backend:
1. Dashboard → eventdecor-backend → **Logs**
2. Ищите строки: `INFO  [alembic.runtime.migration] Context impl PostgresqlImpl`

### 5.2. Ручное применение миграций (если нужно)

Через Render Shell:

1. Dashboard → eventdecor-backend → **Shell**
2. Выполните команды:

```bash
# Перейти в директорию
cd /app

# Применить миграции
alembic upgrade head

# Проверить таблицы
psql $DATABASE_URL -c "\dt"
```

---

## 6. Создание администратора

### Способ 1: Через API (рекомендуется)

Откройте терминал на локальной машине:

```bash
# Замените URL на ваш backend
curl -X POST https://eventdecor-backend-xyz.onrender.com/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin User",
    "email": "admin@eventdecor.ru",
    "password": "admin123",
    "role": "admin"
  }'
```

Ожидаемый ответ:
```json
{
  "success": true,
  "data": {"user_id": 1},
  "message": "User registered successfully"
}
```

### Способ 2: Через Render Shell

1. Dashboard → eventdecor-backend → **Shell**
2. Выполните Python-скрипт:

```python
from app.db.database import SessionLocal
from app.models.models import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

admin = User(
    name="Admin User",
    email="admin@eventdecor.ru",
    password_hash=get_password_hash("admin123"),
    role=UserRole.admin
)

db.add(admin)
db.commit()
db.close()

print("✅ Admin created!")
```

### Способ 3: Через init_db скрипт

1. Dashboard → eventdecor-backend → **Shell**
2. Выполните:

```bash
cd /app
python scripts/init_db.py
```

---

## 7. Проверка работы

### 7.1. Health check

```bash
curl https://eventdecor-backend-xyz.onrender.com/health
```

Ожидаемый ответ:
```json
{"status": "healthy"}
```

### 7.2. API Docs

Откройте в браузере:
```
https://eventdecor-backend-xyz.onrender.com/docs
```

Должна открыться Swagger документация.

### 7.3. Тест входа

```bash
curl -X POST https://eventdecor-backend-xyz.onrender.com/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@eventdecor.ru&password=admin123"
```

Ожидаемый ответ с токеном:
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "user": {...}
  }
}
```

### 7.4. Frontend

1. Откройте URL frontend в браузере
2. Введите credentials:
   - **Email:** admin@eventdecor.ru
   - **Пароль:** admin123
3. Должна открыться Dashboard страница

### 7.5. Проверка API endpoints

```bash
# Получить текущего пользователя
curl https://eventdecor-backend-xyz.onrender.com/api/v1/auth/me \
  -H "Authorization: Bearer <ваш_токен>"

# Получить список лидов
curl https://eventdecor-backend-xyz.onrender.com/api/v1/leads \
  -H "Authorization: Bearer <ваш_токен>"

# Получить Dashboard
curl https://eventdecor-backend-xyz.onrender.com/api/v1/dashboard/overview \
  -H "Authorization: Bearer <ваш_токен>"
```

---

## 8. Troubleshooting

### ❌ Ошибка: "Cold Start" / долгая загрузка

**Проблема:** На бесплатном тарифе сервисы "засыпают" после 15 минут бездействия.

**Решение:**
1. Первый запрос может занимать 30-50 секунд — это нормально
2. Для production используйте Starter план ($7/мес)
3. Или настройте Uptime Robot для пинга каждые 5 минут

---

### ❌ Ошибка CORS

**Симптомы:** Frontend не может подключиться к API, ошибка в консоли браузера.

**Решение:**
1. Проверьте `BACKEND_CORS_ORIGINS` в backend environment variables
2. Должно быть: `https://eventdecor-frontend-xyz.onrender.com`
3. Перезапустите backend: Dashboard → eventdecor-backend → **Manual Deploy**

---

### ❌ Ошибка подключения к БД

**Симптомы:** 500 ошибка, в логах "connection refused".

**Решение:**
1. Проверьте `DATABASE_URL` в environment variables
2. Убедитесь, что БД в том же регионе (Frankfurt)
3. Проверьте статус БД: Dashboard → eventdecor-db

---

### ❌ Ошибка: "Module not found"

**Симптомы:** Backend не запускается, ошибка импорта.

**Решение:**
```bash
# Через Shell проверьте установку пакетов
cd /app
pip list

# Если чего-то нет, переустановите
pip install -r requirements.txt
```

---

### ❌ Frontend показывает "Loading..." бесконечно

**Проблема:** Неверный `NEXT_PUBLIC_API_URL`.

**Решение:**
1. Dashboard → eventdecor-frontend → Environment
2. Проверьте `NEXT_PUBLIC_API_URL`
3. Должен быть полный URL: `https://<backend>.onrender.com/api/v1`
4. Сделайте **Manual Deploy** frontend

---

### ❌ Миграции не применились

**Симптомы:** Таблицы не созданы, ошибка "relation does not exist".

**Решение:**
```bash
# Через Shell:
cd /app
alembic current          # Проверить текущую ревизию
alembic upgrade head     # Применить все миграции
alembic history          # Показать историю миграций
```

---

### ❌ Файлы не сохраняются

**Проблема:** Документы не сохраняются после перезапуска.

**Решение:**
1. Добавьте Persistent Disk:
   - Dashboard → eventdecor-backend → **Add Disk**
   - Size: 1 GB
   - Mount Path: `/app/uploads`
2. Или используйте S3-compatible storage (MinIO, AWS S3)

---

## 📊 Мониторинг после деплоя

### Логи

- **Backend:** Dashboard → eventdecor-backend → Logs
- **Frontend:** Dashboard → eventdecor-frontend → Logs
- **Database:** Dashboard → eventdecor-db → Logs

### Метрики

- **Metrics** → CPU, Memory, Request count
- Настройте алерты при превышении лимитов

### Автоматический деплой

При каждом пуше в ветку `main`:
1. Render автоматически пересоберёт сервисы
2. Применит миграции БД
3. Перезапустит сервисы

---

## 💰 Управление расходами

### Бесплатный тариф (90 дней)

| Ресурс | Лимит |
|--------|-------|
| Web Services | 750 часов/мес |
| PostgreSQL | 1 ГБ, 90 дней |
| Bandwidth | 100 ГБ/мес |

### Starter план (~$21/мес)

| Сервис | Цена |
|--------|------|
| Backend | $7/мес |
| Frontend | $7/мес |
| Database | $7/мес |
| **Итого** | **$21/мес** |

### Экономия

- Удалите неиспользуемые сервисы
- Используйте Free тариф для тестирования
- Настройте auto-suspend для dev окружений

---

## 📞 Поддержка

- **Документация Render:** https://render.com/docs
- **Статус сервиса:** https://status.render.com
- **Support:** support@render.com

---

## ✅ Финальный чек-лист

- [ ] Репозиторий создан и запушен в GitHub
- [ ] Аккаунт Render зарегистрирован
- [ ] Backend сервис создан и работает
- [ ] Frontend сервис создан и работает
- [ ] PostgreSQL база подключена
- [ ] Environment variables настроены
- [ ] Миграции БД применены
- [ ] Администратор создан
- [ ] Health check проходит
- [ ] Вход через frontend работает
- [ ] API endpoints отвечают

**🎉 Поздравляем! Ваша CRM-система развёрнута и готова к работе!**
