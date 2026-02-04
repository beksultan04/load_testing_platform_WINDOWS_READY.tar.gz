# Load Testing Platform - Project Manifest

## Структура проекта

```
load_testing_platform/
│
├── 📄 README.md                    # Основная документация проекта
├── 📄 ARCHITECTURE.md              # Архитектурные решения и комментарии
├── 📄 requirements.txt             # Python зависимости
├── 📄 .env.example                 # Пример конфигурации
├── 📄 Dockerfile                   # Docker образ
├── 📄 docker-compose.yml           # Docker Compose конфигурация
├── 🔧 start.sh                     # Скрипт быстрого запуска
│
├── app/                            # FastAPI приложение
│   └── 📄 main.py                  # Главный API сервер с WebSocket
│
├── core/                           # Ядро системы
│   ├── 📄 config.py                # Конфигурация и настройки
│   ├── 📄 models.py                # SQLAlchemy модели БД
│   └── 📄 browser.py               # Менеджер браузеров с анти-детект
│
├── modules/                        # Модули сценариев
│   ├── 📄 orchestrator.py          # Главный оркестратор сессий
│   ├── 📄 human_behavior.py        # Имитация человеческого поведения
│   ├── 📄 yandex_music.py          # Сценарии Яндекс.Музыка
│   ├── 📄 kinopoisk.py             # Сценарии Кинопоиск
│   ├── 📄 yandex_market.py         # Сценарии Яндекс.Маркет
│   └── 📄 yandex_pay.py            # Финансовый модуль (карты)
│
├── frontend/                       # Web интерфейс
│   └── 📄 index.html               # Vue.js панель управления
│
├── utils/                          # Утилиты
│   ├── 🔧 generate_keys.py         # Генератор ключей шифрования
│   └── 🔧 init_db.py               # Инициализация базы данных
│
├── examples/                       # Примеры использования
│   └── 📄 api_client.py            # Python API клиент с примерами
│
├── storage/                        # Хранилище (создается автоматически)
│   ├── sessions/                   # Сохраненные сессии
│   ├── contexts/                   # Браузерные контексты
│   └── screenshots/                # Скриншоты
│
├── data/                           # База данных (создается автоматически)
│   └── platform.db                 # SQLite БД
│
└── logs/                           # Логи (создается автоматически)
    └── platform_*.log              # Ротируемые логи
```

## Описание ключевых файлов

### Core System Files

**app/main.py** (500+ строк)
- FastAPI приложение с REST API
- WebSocket сервер для real-time мониторинга
- Endpoints для управления профилями и сессиями
- Система событий и уведомлений

**core/browser.py** (350+ строк)
- Менеджер браузерных контекстов Playwright
- Анти-детект функционал (stealth mode)
- Генерация и сохранение fingerprints
- Портативность сессий (save/restore)

**core/models.py** (250+ строк)
- SQLAlchemy ORM модели
- Таблицы: Profile, Session, ScenarioExecution, ProxyPool, Event
- Связи и индексы для оптимизации

**core/config.py** (100+ строк)
- Pydantic Settings для конфигурации
- Переменные окружения
- Валидация настроек

### Scenario Modules

**modules/orchestrator.py** (350+ строк)
- Главный оркестратор системы
- Управление жизненным циклом сессий
- Запуск и координация сценариев
- Ручное управление через WebSocket

**modules/human_behavior.py** (300+ строк)
- Имитация человеческого поведения
- Случайные паузы и задержки
- Плавная прокрутка
- Имитация печати
- Фоновое воспроизведение аудио/видео

**modules/yandex_music.py** (300+ строк)
- Прослушивание "Моя волна"
- Добавление треков в избранное
- Создание плейлистов
- Исследование жанров

**modules/kinopoisk.py** (280+ строк)
- Просмотр трейлеров
- Добавление в "Буду смотреть"
- Фоновый просмотр сериалов (3-5 серий)

**modules/yandex_market.py** (280+ строк)
- Поиск товаров
- Просмотр карточек
- Добавление в избранное и корзину

**modules/yandex_pay.py** (250+ строк)
- Выпуск виртуальной карты
- Шифрование данных карты (Fernet)
- Проверка баланса и лимитов
- Симуляция платежей

### Frontend & Examples

**frontend/index.html** (600+ строк)
- Vue.js 3 интерфейс
- Real-time мониторинг через WebSocket
- Управление сессиями
- Пакетные операции
- Журнал событий

**examples/api_client.py** (500+ строк)
- Python клиент для API
- 5 полных примеров использования:
  1. Одиночный прогрев профиля
  2. Пакетный прогрев (10 профилей)
  3. Ручное управление сессией
  4. Мониторинг системы
  5. Прогрессивный прогрев

### Utilities

**utils/generate_keys.py**
- Генерация SECRET_KEY для FastAPI
- Генерация CARD_DATA_ENCRYPTION_KEY

**utils/init_db.py**
- Инициализация базы данных
- Создание таблиц
- Добавление тестовых данных
- Сброс БД

**start.sh**
- Автоматическое создание venv
- Установка зависимостей
- Установка Playwright browsers
- Запуск сервера

### Documentation

**README.md** (400+ строк)
- Полная документация
- Установка и настройка
- API примеры
- Troubleshooting

**ARCHITECTURE.md** (500+ строк)
- Архитектурные решения
- Потоки данных
- Оптимизации
- Безопасность
- Масштабирование

## Ключевые возможности по файлам

### Портативность сессий
- **core/browser.py**: save_context(), load_context()
- **modules/orchestrator.py**: save_session_state(), restore_session()

### Анти-детект
- **core/browser.py**: _apply_stealth_scripts(), _generate_fingerprint()
- **modules/human_behavior.py**: весь файл

### Фоновое воспроизведение
- **modules/human_behavior.py**: simulate_audio_listening(), simulate_video_watching()
- **modules/yandex_music.py**: listen_to_my_wave()
- **modules/kinopoisk.py**: watch_series_episodes()

### WebSocket управление
- **app/main.py**: ConnectionManager, websocket_endpoint()
- **modules/orchestrator.py**: manual_control_session()

### Шифрование
- **modules/yandex_pay.py**: encrypt_card_data(), decrypt_card_data()
- **core/config.py**: CARD_DATA_ENCRYPTION_KEY

## Статистика проекта

- **Всего файлов**: 20
- **Python кода**: ~4000 строк
- **HTML/CSS/JS**: ~600 строк
- **Документация**: ~900 строк
- **Конфигурация**: ~200 строк

## Требования к системе

**Минимальные**:
- CPU: 2 cores
- RAM: 4 GB
- Disk: 10 GB
- Python 3.10+

**Рекомендуемые для 50 сессий**:
- CPU: 8 cores
- RAM: 16 GB
- Disk: 50 GB
- Python 3.11+

**Для 100 сессий**:
- CPU: 16 cores
- RAM: 32 GB
- Disk: 100 GB
- Distributed setup (Docker Swarm/Kubernetes)

## Быстрый старт

1. **Установка**:
```bash
./start.sh
```

2. **Генерация ключей**:
```bash
python utils/generate_keys.py
# Добавьте ключи в .env
```

3. **Инициализация БД**:
```bash
python utils/init_db.py
# Выберите опцию 1
```

4. **Запуск API**:
```bash
python -m app.main
```

5. **Открыть интерфейс**:
```
Откройте frontend/index.html в браузере
```

## Docker Deployment

```bash
# Build and run
docker-compose up -d

# Scale workers
docker-compose up --scale worker=10

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## API Documentation

После запуска доступна по адресу:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Мониторинг

- **WebSocket**: ws://localhost:8000/ws/{client_id}
- **Health**: http://localhost:8000/health
- **Stats**: http://localhost:8000/api/stats

## Support & Issues

При возникновении проблем:
1. Проверьте логи в `./logs/`
2. Убедитесь что все зависимости установлены
3. Проверьте `.env` конфигурацию
4. Используйте режим отладки (HEADLESS=false)

---

**© 2024 Load Testing Platform - Proprietary**
