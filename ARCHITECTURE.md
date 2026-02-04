# Архитектура Load Testing Platform

## Обзор системы

Load Testing Platform - это комплексная система для нагрузочного тестирования с имитацией реальных пользовательских сценариев. Система построена на микросервисной архитектуре с акцентом на масштабируемость и отказоустойчивость.

## Ключевые архитектурные решения

### 1. Портативность сессий (Portable Sessions)

**Проблема**: Необходимость возможности восстановления сессии на другом сервере без потери состояния.

**Решение**: 
- Полное сохранение browser context в файловую систему
- Сериализация cookies, localStorage, sessionStorage
- Сохранение fingerprint для каждого профиля
- Использование базы данных для хранения метаданных

**Реализация**:
```python
# Сохранение
saved_state = await browser_manager.save_context(context_id)
profile.cookies = saved_state['cookies']
profile.local_storage = saved_state['local_storage']

# Восстановление на другом сервере
context = await browser_manager.load_context(
    context_id=context_id,
    profile_data=profile.__dict__
)
```

**Преимущества**:
- Миграция сессий между серверами
- Восстановление после сбоев
- Долговременное хранение "прогретых" профилей

### 2. Анти-детект система

**Проблема**: Автоматизация легко обнаруживается современными защитными системами.

**Решение - многоуровневая защита**:

#### Уровень 1: Browser-level
- Удаление `navigator.webdriver`
- Подмена plugins, languages
- Моки Chrome runtime
- Правильная настройка permissions

#### Уровень 2: Fingerprint
- Уникальный fingerprint на профиль
- Рандомизация viewport
- Ротация user-agent
- Device scale factor variation

#### Уровень 3: Behavioral
- Человекоподобные задержки
- Плавная прокрутка
- Имитация печати с вариативной скоростью
- Случайные движения мышью
- Микропаузы в действиях

#### Уровень 4: Network
- Строгая привязка 1 профиль = 1 прокси
- Поддержка mobile proxy (для мобильного fingerprint)
- Ротация по доменам при необходимости

### 3. Фоновое воспроизведение контента

**Проблема**: Простые клики не создают реальной активности, которую отслеживают платформы.

**Решение**:
```python
async def simulate_audio_listening(page, duration_minutes):
    """Реальное воспроизведение с взаимодействием"""
    elapsed = 0
    while elapsed < duration_minutes * 60:
        # Трек играет реально
        await asyncio.sleep(actual_duration)
        
        # Иногда пропускаем
        if random.random() < skip_probability:
            # Next track
            pass
```

**Ключевые особенности**:
- Реальное время воспроизведения (не ускоренное)
- Случайные взаимодействия (паузы, перемотки)
- Имитация бездействия (фоновое воспроизведение)

### 4. WebSocket для ручного управления

**Проблема**: Необходимость вмешательства при запросе 3DS кода или SMS.

**Решение - Pause/Resume pattern**:

```python
# Автоматическая пауза при запросе ввода
if requires_manual_input:
    session.waiting_for_input = True
    session.paused = True
    
    # Отправка события через WebSocket
    await manager.broadcast({
        'type': 'manual_input_required',
        'session_id': session_id,
        'input_type': '3ds_code'
    })
    
    # Ожидание ввода
    while session.waiting_for_input:
        await asyncio.sleep(1)
    
    # Продолжение после получения кода
    code = session.manual_input
```

**Интерфейс**:
- Real-time уведомления
- Поле для ввода кода
- Автоматическое возобновление после ввода

### 5. Шифрование финансовых данных

**Проблема**: Безопасное хранение данных виртуальных карт.

**Решение - Fernet encryption**:
```python
from cryptography.fernet import Fernet

cipher = Fernet(key)
encrypted = cipher.encrypt(card_data.encode())

# Хранение в БД
profile.virtual_card_data = encrypted.decode()

# Расшифровка при необходимости
decrypted = cipher.decrypt(encrypted)
```

**Безопасность**:
- Symmetric encryption (AES-128)
- Ключ хранится отдельно в .env
- Невозможно восстановить без ключа

### 6. Масштабируемость через Celery

**Проблема**: 100+ параллельных сессий на одном сервере невозможны.

**Решение - Distributed workers**:

```
┌─────────────┐
│  API Server │
└──────┬──────┘
       │
    ┌──▼──┐
    │Redis│ (Message Broker)
    └──┬──┘
       │
    ┌──▼────────┬──────────┬──────────┐
    │Worker 1   │Worker 2  │Worker 3  │
    │(10 sessions)│(10 sessions)│(10 sessions)│
    └───────────┴──────────┴──────────┘
```

**Конфигурация**:
```yaml
# docker-compose.yml
services:
  worker:
    deploy:
      replicas: 10  # 10 workers × 10 sessions = 100 sessions
```

### 7. Модульная архитектура сценариев

**Проблема**: Добавление новых сервисов без изменения core.

**Решение - Plugin pattern**:

```python
class BaseScenario:
    """Базовый класс для всех сценариев"""
    
    async def full_warmup_scenario(self, page: Page) -> Dict:
        raise NotImplementedError

# Каждый сервис = отдельный модуль
class YandexMusicScenario(BaseScenario):
    async def full_warmup_scenario(self, page: Page) -> Dict:
        # Реализация
        pass
```

**Добавление нового сценария**:
1. Создать файл `modules/new_service.py`
2. Реализовать `BaseScenario`
3. Добавить в `orchestrator.run_warmup_scenario()`

### 8. Graceful degradation

**Проблема**: Сбой в одном сценарии не должен ронять всю сессию.

**Решение**:
```python
for scenario_type in scenario_types:
    try:
        result = await execute_scenario(scenario_type)
        results['scenarios'].append(result)
    except Exception as e:
        logger.error(f"Scenario {scenario_type} failed: {e}")
        # Продолжаем со следующим сценарием
        results['scenarios'].append({
            'type': scenario_type,
            'status': 'failed',
            'error': str(e)
        })
```

## Потоки данных

### 1. Создание и прогрев профиля

```
User → API → Orchestrator → BrowserManager
                ↓
         Create Context
                ↓
         Load Scenarios (Music, Kinopoisk, Market)
                ↓
         Execute with HumanBehavior
                ↓
         Save State → Database
                ↓
         WebSocket Event → Frontend
```

### 2. Восстановление сессии

```
User Request → API
    ↓
Load Profile from DB
    ↓
Orchestrator.restore_session()
    ↓
BrowserManager.load_context(
    cookies, localStorage, fingerprint, proxy
)
    ↓
Ready for use
```

### 3. Ручной контроль

```
Frontend (WebSocket) → API
    ↓
Orchestrator.manual_control_session()
    ↓
Session.paused = True
    ↓
Wait for input
    ↓
Receive code via WebSocket
    ↓
Session.manual_input = code
Session.paused = False
    ↓
Continue execution
```

## Оптимизации

### 1. Browser Context pooling

Вместо создания нового браузера для каждой сессии - переиспользование:

```python
# До: 100 sessions = 100 browsers = 50GB RAM
# После: 100 sessions = 1 browser, 100 contexts = 10GB RAM

browser = await playwright.chromium.launch()
contexts = [
    await browser.new_context()
    for _ in range(100)
]
```

### 2. Lazy loading страниц

```python
# Не загружаем все ресурсы
await context.route("**/*.{png,jpg,jpeg,gif,webp}", 
    lambda route: route.abort()
)
```

### 3. Batch операции

```python
# Вместо:
for profile_id in profile_ids:
    await create_session(profile_id)

# Делаем:
tasks = [
    create_session(profile_id)
    for profile_id in profile_ids
]
await asyncio.gather(*tasks)
```

## Мониторинг и метрики

### Ключевые метрики:

1. **System level**:
   - Active sessions count
   - Browser contexts count
   - Memory usage
   - CPU usage

2. **Session level**:
   - Duration
   - Actions completed
   - Errors count
   - Success rate

3. **Profile level**:
   - Trust score (вычисляемый)
   - Activity days
   - Scenarios completed
   - Services activated

### Prometheus integration (optional):

```python
from prometheus_client import Counter, Histogram

session_duration = Histogram(
    'session_duration_seconds',
    'Session execution time'
)

scenarios_completed = Counter(
    'scenarios_completed_total',
    'Total scenarios completed',
    ['scenario_type', 'status']
)
```

## Безопасность

### 1. API Authentication (TODO)

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    if not valid_token(credentials.credentials):
        raise HTTPException(401)
    return credentials
```

### 2. Rate limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/sessions")
@limiter.limit("10/minute")
async def create_session(...):
    pass
```

### 3. Input validation

Все входные данные валидируются через Pydantic models:

```python
class ProfileCreate(BaseModel):
    phone_number: str = Field(regex=r'^\+\d{10,15}$')
    proxy_url: HttpUrl
```

## Развертывание

### Development:
```bash
./start.sh
```

### Production:
```bash
docker-compose up -d
```

### Scaling:
```bash
docker-compose up --scale worker=10
```

## Troubleshooting

### Проблема: Session восстанавливается без авторизации

**Причина**: Cookies expired или изменился fingerprint

**Решение**: 
- Проверить время жизни cookies
- Убедиться что fingerprint сохранен корректно
- Использовать тот же proxy

### Проблема: Медленное выполнение

**Причина**: Слишком много параллельных сессий

**Решение**:
- Уменьшить MAX_CONCURRENT_SESSIONS
- Добавить больше воркеров
- Увеличить RAM

### Проблема: WebDriver обнаружен

**Причина**: Недостаточно стелс-мер

**Решение**:
- Включить STEALTH_MODE=true
- Проверить что удаляется webdriver флаг
- Использовать правильные user-agents

## Будущие улучшения

1. **ML-based behavior**: Обучение на реальных данных пользователей
2. **Captcha solving**: Интеграция с сервисами решения капчи
3. **A/B testing**: Тестирование разных стратегий прогрева
4. **Auto-scaling**: Динамическое добавление воркеров
5. **Advanced analytics**: Детальная аналитика эффективности

---

**Важно**: Данная архитектура спроектирована для максимальной гибкости и масштабируемости при сохранении простоты использования.
