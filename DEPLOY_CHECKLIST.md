# ✅ Чек-лист деплоя на Render

## Перед деплоем

- [ ] Удалить `.env` из репозитория (добавлен в `.gitignore`)
- [ ] Обновить `SECRET_KEY` на случайную строку
- [ ] Проверить, что все файлы закоммичены
- [ ] Push в GitHub (branch: `main`)

## После деплоя

- [ ] Backend доступен по URL
- [ ] Frontend доступен по URL
- [ ] API Docs: `https://your-backend.onrender.com/docs`
- [ ] Health check: `https://your-backend.onrender.com/health`
- [ ] Создан пользователь admin
- [ ] CORS настроен правильно

## Переменные окружения (проверить)

### Backend
- [ ] `DATABASE_URL` — подключён автоматически
- [ ] `SECRET_KEY` — сгенерирован
- [ ] `BACKEND_CORS_ORIGINS` — URL frontend

### Frontend
- [ ] `NEXT_PUBLIC_API_URL` — URL backend

---

## Команды для проверки

```bash
# Проверка backend
curl https://your-backend.onrender.com/health

# Проверка API
curl https://your-backend.onrender.com/

# Создание админа
curl -X POST https://your-backend.onrender.com/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Admin","email":"admin@eventdecor.ru","password":"admin123","role":"admin"}'
```

---

## Стоимость

~$21/мес (Starter план):
- Backend: $7
- Frontend: $7
- Database: $7
