# 🚀 Деплой на Render

## 📖 Полная инструкция

**Рекомендуем использовать подробную пошаговую инструкцию:**
👉 [DEPLOY_RENDER_STEP_BY_STEP.md](./DEPLOY_RENDER_STEP_BY_STEP.md)

В ней описаны:
- Подготовка репозитория GitHub
- Регистрация на Render
- Автоматический деплой через Blueprint
- Ручной деплой (пошагово)
- Настройка БД и миграции
- Создание администратора
- Проверка работы
- Troubleshooting

---

## Краткая версия

### Вариант 1: Автоматический деплой (рекомендуется)

1. **Создайте новый Blueprint на Render:**
   - Зайдите в [Render Dashboard](https://dashboard.render.com/)
   - Нажмите "New +" → "Blueprint"
   - Подключите ваш GitHub репозиторий
   - Render автоматически прочитает `render.yaml` и создаст все сервисы

2. **Настройте переменные окружения:**
   - Render автоматически создаст PostgreSQL базу данных
   - `SECRET_KEY` сгенерируется автоматически
   - Проверьте, что `BACKEND_CORS_ORIGINS` содержит URL вашего frontend

3. **Дождитесь деплоя:**
   - Backend: ~2-3 минуты
   - Frontend: ~1-2 минуты
   - Database: ~1 минута

### Вариант 2: Ручной деплой

#### Backend

1. Создайте новый Web Service:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

2. Добавьте переменные окружения:
   ```
   PYTHON_VERSION=3.11.0
   SECRET_KEY=<your-secret-key>
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

3. Подключите PostgreSQL базу данных

#### Frontend

1. Создайте новый Web Service:
   - **Root Directory:** `frontend`
   - **Build Command:** `npm install && npm run build`
   - **Start Command:** `npm run start`

2. Добавьте переменные окружения:
   ```
   NODE_VERSION=20.0.0
   NEXT_PUBLIC_API_URL=https://your-backend.onrender.com/api/v1
   ```

---

## 📊 Тарифы (Starter Plan)

| Сервис | Цена/мес |
|--------|----------|
| Backend (Web Service) | $7 |
| Frontend (Web Service) | $7 |
| PostgreSQL Database | $7 |
| **Итого** | **~$21/мес** |

---

## 🔧 После деплоя

### 1. Создайте админа

Подключитесь к консоли backend через Render Dashboard:

```bash
python scripts/init_db.py
```

Или создайте через API:

```bash
curl -X POST https://your-backend.onrender.com/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin",
    "email": "admin@eventdecor.ru",
    "password": "admin123",
    "role": "admin"
  }'
```

### 2. Проверьте здоровье API

```bash
curl https://your-backend.onrender.com/health
```

### 3. Откройте приложение

Перейдите по URL вашего frontend: `https://eventdecor-frontend.onrender.com`

---

## ⚠️ Важные замечания

1. **Холодный старт:** На бесплатном тарифе сервисы "засыпают" после 15 минут бездействия. Первый запрос может занять до 30 секунд.

2. **Постоянное хранилище:** Для файлов документов подключите Render Disk (1GB включён в Starter).

3. **Миграции БД:** При каждом деплое backend автоматически запускает миграции Alembic.

4. **Логи:** Все логи доступны в Render Dashboard → Logs.

---

## 🔍 Troubleshooting

### Ошибка CORS
Убедитесь, что `BACKEND_CORS_ORIGINS` содержит правильный URL frontend.

### Ошибка подключения к БД
Проверьте, что `DATABASE_URL` содержит правильный connection string.

### Frontend не видит API
Проверьте `NEXT_PUBLIC_API_URL` — должен быть полный URL backend.

---

## 📈 Мониторинг

- **Render Dashboard:** https://dashboard.render.com/
- **Логи:** Services → Your Service → Logs
- **Метрики:** Services → Your Service → Metrics
