# Load Testing Platform

Комплексная платформа для нагрузочного тестирования с имитацией реальных пользовательских сценариев на базе Python (FastAPI + Playwright).

## 🎯 Основные возможности

### 1. Управление профилями и сессиями
- Создание и управление тестовыми профилями пользователей
- Привязка 1 профиль = 1 прокси (mobile/residential/datacenter)
- Полное сохранение состояния браузера (cookies, localStorage, fingerprint)
- Портативность сессий - возможность восстановления на любом сервере

### 2. Имитация пользовательских сценариев

#### Яндекс.Музыка
- Прослушивание "Моя волна" (фоновое воспроизведение)
- Добавление треков в "Мне нравится" (10+ треков)
- Создание плейлистов
- Исследование жанров

#### Кинопоиск
- Просмотр трейлеров (2-3 шт)
- Добавление фильмов в "Буду смотреть" (5+ фильмов)
- Фоновый просмотр серий сериалов (3-5 серий по 15-25 минут)

#### Яндекс.Маркет
- Поиск товаров по ключевым словам
- Просмотр карточек товаров
- Добавление в избранное
- Добавление в корзину

#### Яндекс.Пэй
- Автоматический выпуск виртуальной карты
- Сохранение реквизитов карты (зашифрованно)
- Проверка лимитов и баланса

### 3. Человекоподобное поведение
- Случайные паузы между действиями
- Плавная прокрутка страниц
- Имитация печати с задержками между символами
- Движения мышью
- Случайные взаимодействия (паузы, перемотки в видео)

### 4. Анти-детект функционал
- Удаление webdriver флагов
- Подмена navigator.plugins
- Рандомизация viewport
- Ротация user-agent
- Fingerprint генерация и сохранение
- Stealth режим Playwright

### 5. WebSocket мониторинг
- Real-time трансляция событий
- Управление сессиями через WebSocket
- Пауза/возобновление сценариев
- Ручной ввод кодов (SMS, 3DS)

### 6. Пакетные операции
- Запуск до 100 параллельных сессий
- Batch warmup для множества профилей
- Распределение нагрузки

## 📋 Требования

- Python 3.10+
- Node.js (для Playwright)
- Redis (опционально, для масштабирования)
- 4GB+ RAM для 10 параллельных сессий
- Прокси-серверы (mobile/residential рекомендуется)

## 🚀 Установка

### 1. Установка зависимостей

```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установка Python пакетов
pip install -r requirements.txt

# Установка Playwright browsers
playwright install chromium
```

### 2. Конфигурация

Создайте `.env` файл:

```env
# API Settings
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Database
DATABASE_URL=sqlite+aiosqlite:///./data/platform.db

# Browser
HEADLESS=true
MAX_CONCURRENT_SESSIONS=100

# Proxy
PROXY_ROTATION_ENABLED=true
MOBILE_PROXY_RATIO=0.7

# Security
SECRET_KEY=your-secret-key-here-change-in-production
CARD_DATA_ENCRYPTION_KEY=your-32-byte-base64-key-here

# Features
YANDEX_MUSIC_ENABLED=true
KINOPOISK_ENABLED=true
YANDEX_MARKET_ENABLED=true
AUTO_CARD_ISSUE=true
```

### 3. Генерация ключа шифрования

```python
from cryptography.fernet import Fernet
key = Fernet.generate_key()
print(key.decode())  # Добавьте в .env как CARD_DATA_ENCRYPTION_KEY
```

## 🎮 Использование

### Запуск сервера

```bash
cd load_testing_platform
python -m app.main
```

Сервер будет доступен на `http://localhost:8000`

### Web интерфейс

Откройте `frontend/index.html` в браузере для доступа к панели управления.

### API примеры

#### Создание профиля

```bash
curl -X POST http://localhost:8000/api/profiles \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+79991234567",
    "proxy_url": "http://user:pass@proxy.example.com:8080",
    "proxy_type": "mobile"
  }'
```

#### Создание сессии

```bash
curl -X POST http://localhost:8000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "profile_id": 1,
    "scenarios": ["music", "kinopoisk", "market"]
  }'
```

#### Запуск сценариев

```bash
curl -X POST http://localhost:8000/api/sessions/{session_id}/scenarios/run \
  -H "Content-Type: application/json" \
  -d '{
    "scenarios": ["music", "pay"]
  }'
```

#### Batch операция

```bash
curl -X POST http://localhost:8000/api/batch/warmup \
  -H "Content-Type: application/json" \
  -d '{
    "profile_ids": [1, 2, 3, 4, 5],
    "scenarios": ["music", "kinopoisk", "market", "pay"]
  }'
```

## 🔧 Архитектура

```
load_testing_platform/
├── app/
│   └── main.py                 # FastAPI приложение
├── core/
│   ├── config.py               # Конфигурация
│   ├── models.py               # SQLAlchemy модели
│   └── browser.py              # Менеджер браузеров
├── modules/
│   ├── orchestrator.py         # Главный оркестратор
│   ├── human_behavior.py       # Имитация поведения
│   ├── yandex_music.py         # Сценарии Музыки
│   ├── kinopoisk.py            # Сценарии Кинопоиска
│   ├── yandex_market.py        # Сценарии Маркета
│   └── yandex_pay.py           # Финансовый модуль
├── storage/
│   ├── sessions/               # Сохраненные сессии
│   ├── contexts/               # Браузерные контексты
│   └── screenshots/            # Скриншоты
├── frontend/
│   └── index.html              # Vue.js интерфейс
└── requirements.txt
```

## 📊 Мониторинг

### WebSocket подключение

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/client-id');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Event:', data);
};

// Подписка на сессию
ws.send(JSON.stringify({
  type: 'subscribe_session',
  session_id: 'your-session-id'
}));
```

### Управление через WebSocket

```javascript
// Пауза сессии
ws.send(JSON.stringify({
  type: 'control',
  session_id: 'session-id',
  action: 'pause'
}));

// Ввод кода
ws.send(JSON.stringify({
  type: 'control',
  session_id: 'session-id',
  action: 'input_code',
  params: { code: '123456' }
}));
```

## 🔐 Безопасность

### Шифрование данных карт

Все данные виртуальных карт шифруются с использованием Fernet (AES-128):

```python
from modules.yandex_pay import YandexPayScenario

scenario = YandexPayScenario(context)
encrypted_card = scenario.encrypt_card_data({
    'pan': '2200 1234 5678 9012',
    'expiry': '12/25',
    'cvv': '123'
})
```

### Портативность сессий

Сохраненные сессии можно переносить между серверами:

```python
# Сервер 1: Сохранение
saved_state = await orchestrator.save_session_state(session_id)
# Сохраните saved_state в базу данных

# Сервер 2: Восстановление
context = await orchestrator.restore_session(session_id, profile)
```

## 🎯 Примеры использования

### Полный цикл прогрева профиля

```python
from modules.orchestrator import orchestrator
from core.models import Profile

# Создание профиля
profile = Profile(
    phone_number="+79991234567",
    proxy_url="http://user:pass@proxy.com:8080",
    fingerprint=None
)

# Создание сессии
session_id = await orchestrator.create_profile_session(
    profile=profile,
    session_config={"scenarios": ["music", "kinopoisk", "market", "pay"]}
)

# Запуск прогрева
result = await orchestrator.run_warmup_scenario(
    session_id=session_id,
    scenario_types=["music", "kinopoisk", "market", "pay"]
)

# Сохранение состояния
saved_state = await orchestrator.save_session_state(session_id)
```

### Ручное управление сессией

```python
# Пауза
await orchestrator.manual_control_session(
    session_id, 
    action='pause'
)

# Скриншот
await orchestrator.manual_control_session(
    session_id,
    action='screenshot'
)

# Ввод кода подтверждения
await orchestrator.manual_control_session(
    session_id,
    action='input_code',
    params={'code': '123456'}
)
```

## 📈 Масштабирование

### Использование Redis для очереди

```python
# В core/config.py
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

# Запуск Celery worker
celery -A app.celery worker --loglevel=info --concurrency=10
```

### Распределенная архитектура

Для обработки 100+ параллельных сессий:

1. Несколько worker серверов с Playwright
2. Центральный API сервер (FastAPI)
3. Redis для координации
4. PostgreSQL для хранения данных
5. Separate прокси-пулы для каждого воркера

## 🐛 Отладка

### Просмотр логов

```bash
tail -f logs/platform_*.log
```

### Режим отладки

```python
# В core/config.py
HEADLESS = False  # Показывать браузер
LOG_LEVEL = "DEBUG"
```

### Ручное тестирование сценария

```python
from playwright.async_api import async_playwright
from modules.yandex_music import YandexMusicScenario

async with async_playwright() as p:
    browser = await p.chromium.launch(headless=False)
    context = await browser.new_context()
    page = await context.new_page()
    
    scenario = YandexMusicScenario(context)
    result = await scenario.full_warmup_scenario(page)
    
    print(result)
```

## ⚠️ Важные замечания

1. **Портативность**: Браузерные контексты сохраняются с полным состоянием и могут быть восстановлены на любом сервере
2. **Прокси**: Жесткая привязка 1 профиль = 1 прокси обязательна для корректной работы
3. **Фоновое воспроизведение**: Модули Music и Kinopoisk выполняют реальное воспроизведение контента, а не просто клики
4. **Ручной ввод**: При необходимости 3DS или SMS кода, система автоматически переходит в режим паузы и ожидает ввода через WebSocket

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи в `./logs/`
2. Убедитесь что прокси работают
3. Проверьте доступность Яндекс сервисов
4. Используйте режим отладки с `HEADLESS=false`

## 📄 Лицензия

Proprietary - для внутреннего использования

---

**⚡ Важно**: Данная система предназначена исключительно для нагрузочного тестирования в контролируемых условиях. Использование для автоматизации реальных действий требует соблюдения условий использования соответствующих сервисов.
