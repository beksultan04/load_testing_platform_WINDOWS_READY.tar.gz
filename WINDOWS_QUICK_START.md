# 🪟 Load Testing Platform - Быстрый старт для Windows

## 📋 Требования

1. **Windows 10/11**
2. **Python 3.10 или выше**
   - Скачать: https://www.python.org/downloads/
   - ⚠️ При установке ОБЯЗАТЕЛЬНО отметьте галочку **"Add Python to PATH"**

## 🚀 Способ 1: Автоматическая установка (РЕКОМЕНДУЕТСЯ)

### Шаг 1: Установка

1. Откройте папку с проектом
2. **Дважды кликните на файл `INSTALL.bat`**
3. Дождитесь завершения установки (3-5 минут)

Скрипт автоматически:
- Проверит Python
- Создаст виртуальное окружение
- Установит все зависимости
- Установит браузеры Playwright
- Создаст конфигурацию
- Сгенерирует ключи безопасности
- Инициализирует базу данных

### Шаг 2: Запуск

После установки для запуска используйте **ЛЮБОЙ** из способов:

**Вариант A (самый простой):**
- Дважды кликните на `START_SERVER.bat`

**Вариант B:**
- Дважды кликните на `run.bat`

**Вариант C:**
- Откройте командную строку (cmd) в папке проекта
- Запустите: `python run.py`

### Шаг 3: Использование

После запуска откройте в браузере:

1. **API Документация**: http://localhost:8000/docs
2. **Web Интерфейс**: Откройте файл `frontend/index.html` в браузере

## 🔧 Способ 2: Ручная установка

Если автоматическая установка не сработала:

### 1. Откройте командную строку (cmd)

```
Win + R → cmd → Enter
cd путь\к\папке\load_testing_platform
```

### 2. Установите зависимости

```cmd
REM Создание виртуального окружения
python -m venv venv

REM Активация
venv\Scripts\activate

REM Установка пакетов
pip install -r requirements.txt

REM Установка браузеров Playwright
playwright install chromium
```

### 3. Настройка

```cmd
REM Копирование конфигурации
copy .env.example .env

REM Генерация ключей
python utils\generate_keys.py
```

Откройте файл `.env` в блокноте и вставьте сгенерированные ключи.

### 4. Инициализация базы данных

```cmd
python utils\init_db.py
```

Выберите опцию `1` (Initialize database)

### 5. Запуск

```cmd
python -m app.main
```

## 🐛 Решение проблем

### Ошибка: "Python не найден"

**Решение:**
1. Установите Python с https://www.python.org/downloads/
2. При установке отметьте **"Add Python to PATH"**
3. Перезагрузите компьютер
4. Проверьте: откройте cmd и введите `python --version`

### Ошибка: "pip не найден"

**Решение:**
```cmd
python -m ensurepip --upgrade
```

### Ошибка: "venv\Scripts\activate не работает"

**Решение:**
```cmd
REM Используйте полный путь
C:\путь\к\проекту\venv\Scripts\activate.bat
```

### Ошибка: "Playwright browsers не установлены"

**Решение:**
```cmd
venv\Scripts\activate
python -m playwright install chromium --with-deps
```

### Ошибка при запуске: "No module named 'app'"

**Решение:**
Убедитесь что вы находитесь в корневой папке проекта:
```cmd
cd load_testing_platform
python -m app.main
```

### Ошибка: "Access denied" или "Permission denied"

**Решение:**
1. Запустите cmd **от имени администратора**
2. Или отключите антивирус на время установки

### Порт 8000 занят

**Решение:**
Откройте `.env` и измените:
```
API_PORT=8080
```

## 📱 Быстрая проверка работы

После запуска сервера:

### 1. Проверка API

Откройте в браузере: http://localhost:8000/health

Должны увидеть:
```json
{
  "status": "healthy",
  "timestamp": "...",
  "active_sessions": 0,
  "browser_contexts": 0
}
```

### 2. Тест создания сессии

Откройте PowerShell и выполните:

```powershell
$body = @{
    profile_id = 1
    scenarios = @("music")
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/sessions" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

### 3. Использование Web интерфейса

1. Откройте файл `frontend\index.html` в браузере (Chrome/Edge)
2. Вы увидите панель управления
3. Попробуйте создать тестовую сессию

## 🎯 Следующие шаги

После успешного запуска:

1. **Изучите документацию**: `README.md`
2. **Посмотрите примеры**: `examples\api_client.py`
3. **Настройте прокси**: в файле `.env`
4. **Создайте профили**: через API или Web интерфейс

## 💡 Полезные команды

```cmd
REM Просмотр логов
type logs\platform_*.log

REM Остановка сервера
Ctrl + C

REM Повторная инициализация БД
python utils\init_db.py

REM Проверка установленных пакетов
venv\Scripts\pip list
```

## 🆘 Получение помощи

Если ничего не помогает:

1. Проверьте логи в папке `logs\`
2. Убедитесь что Python 3.10+
3. Попробуйте установить в режиме отладки:
   ```cmd
   set PYTHONVERBOSE=1
   python setup.py
   ```
4. Создайте issue с описанием проблемы и текстом ошибки

## 📦 Альтернатива: Docker

Если ничего не работает, используйте Docker:

1. Установите Docker Desktop для Windows
2. В папке проекта выполните:
   ```cmd
   docker-compose up -d
   ```
3. Готово! API на http://localhost:8000

## ✅ Чек-лист успешной установки

- [ ] Python 3.10+ установлен
- [ ] `python --version` работает в cmd
- [ ] `INSTALL.bat` выполнен без ошибок
- [ ] Файл `venv\` создан
- [ ] Файл `.env` существует
- [ ] `START_SERVER.bat` запускает сервер
- [ ] http://localhost:8000/health отвечает
- [ ] `frontend\index.html` открывается в браузере

Если все пункты выполнены - установка прошла успешно! 🎉

---

**Нужна помощь?** Напишите в поддержку с подробным описанием проблемы.
