#!/usr/bin/env python3
"""
Автоматическая установка Load Testing Platform
Работает на Windows, Linux, macOS
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class Colors:
    """ANSI цвета для терминала"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_colored(message, color=Colors.RESET):
    """Печать цветного текста"""
    if platform.system() == 'Windows':
        print(message)  # На Windows цвета могут не работать в cmd
    else:
        print(f"{color}{message}{Colors.RESET}")


def print_step(step_num, total, message):
    """Красивый вывод шага"""
    print_colored(f"\n[{step_num}/{total}] {message}", Colors.BOLD + Colors.BLUE)


def run_command(command, description=""):
    """Запуск команды с обработкой ошибок"""
    if description:
        print(f"  → {description}...")
    
    try:
        if isinstance(command, str):
            result = subprocess.run(
                command, 
                shell=True, 
                check=True, 
                capture_output=True, 
                text=True
            )
        else:
            result = subprocess.run(
                command, 
                check=True, 
                capture_output=True, 
                text=True
            )
        
        if result.stdout:
            print(f"    {result.stdout.strip()}")
        
        return True
    except subprocess.CalledProcessError as e:
        print_colored(f"  ✗ Ошибка: {e}", Colors.RED)
        if e.stderr:
            print_colored(f"    {e.stderr}", Colors.RED)
        return False


def check_python_version():
    """Проверка версии Python"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print_colored(f"✗ Требуется Python 3.10+, у вас {version.major}.{version.minor}", Colors.RED)
        print_colored("Скачайте с https://www.python.org/downloads/", Colors.YELLOW)
        return False
    
    print_colored(f"✓ Python {version.major}.{version.minor}.{version.micro}", Colors.GREEN)
    return True


def create_venv():
    """Создание виртуального окружения"""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print_colored("  → venv уже существует, пропускаем", Colors.YELLOW)
        return True
    
    try:
        import venv
        print("  → Создание виртуального окружения...")
        venv.create("venv", with_pip=True)
        print_colored("  ✓ Виртуальное окружение создано", Colors.GREEN)
        return True
    except Exception as e:
        print_colored(f"  ✗ Ошибка создания venv: {e}", Colors.RED)
        return False


def get_pip_command():
    """Получить команду pip для текущей ОС"""
    if platform.system() == 'Windows':
        return "venv\\Scripts\\pip.exe"
    else:
        return "venv/bin/pip"


def get_python_command():
    """Получить команду python для текущей ОС"""
    if platform.system() == 'Windows':
        return "venv\\Scripts\\python.exe"
    else:
        return "venv/bin/python"


def install_requirements():
    """Установка зависимостей"""
    pip_cmd = get_pip_command()
    
    print("  → Обновление pip...")
    run_command(f"{pip_cmd} install --upgrade pip", "")
    
    print("  → Установка зависимостей (это может занять несколько минут)...")
    if run_command(f"{pip_cmd} install -r requirements.txt", ""):
        print_colored("  ✓ Зависимости установлены", Colors.GREEN)
        return True
    return False


def install_playwright():
    """Установка браузеров Playwright"""
    python_cmd = get_python_command()
    
    print("  → Установка Playwright Chromium (это может занять 1-2 минуты)...")
    if run_command(f"{python_cmd} -m playwright install chromium", ""):
        print_colored("  ✓ Playwright установлен", Colors.GREEN)
        return True
    return False


def create_env_file():
    """Создание .env файла"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print_colored("  → .env уже существует, пропускаем", Colors.YELLOW)
        return True
    
    if not env_example.exists():
        print_colored("  ✗ .env.example не найден", Colors.RED)
        return False
    
    # Копируем .env.example в .env
    with open(env_example, 'r', encoding='utf-8') as f:
        content = f.read()
    
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print_colored("  ✓ .env файл создан", Colors.GREEN)
    return True


def generate_keys():
    """Генерация ключей безопасности"""
    python_cmd = get_python_command()
    
    print("  → Генерация ключей безопасности...")
    
    try:
        # Генерируем ключи
        result = subprocess.run(
            [python_cmd, "-c", """
import secrets
from cryptography.fernet import Fernet
print(f"SECRET_KEY={secrets.token_urlsafe(32)}")
print(f"CARD_DATA_ENCRYPTION_KEY={Fernet.generate_key().decode()}")
"""],
            capture_output=True,
            text=True,
            check=True
        )
        
        keys = result.stdout.strip().split('\n')
        
        # Обновляем .env
        env_file = Path(".env")
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        for key_line in keys:
            key_name, key_value = key_line.split('=', 1)
            # Заменяем placeholder на реальный ключ
            content = content.replace(
                f"{key_name}=your-", 
                f"{key_name}={key_value[:20]}..."  # Показываем только начало
            )
            content = content.replace(
                f"{key_name}=change-me",
                f"{key_name}={key_value[:20]}..."
            )
            # Записываем полный ключ
            import re
            pattern = f"{key_name}=.*"
            content = re.sub(pattern, f"{key_name}={key_value}", content)
        
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print_colored("  ✓ Ключи сгенерированы и добавлены в .env", Colors.GREEN)
        return True
        
    except Exception as e:
        print_colored(f"  ✗ Ошибка генерации ключей: {e}", Colors.RED)
        return False


def create_directories():
    """Создание необходимых директорий"""
    dirs = [
        "storage/sessions",
        "storage/contexts",
        "storage/screenshots",
        "data",
        "logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print_colored("  ✓ Директории созданы", Colors.GREEN)
    return True


def init_database():
    """Инициализация базы данных"""
    python_cmd = get_python_command()
    
    print("  → Инициализация базы данных...")
    
    # Создаём упрощённый скрипт инициализации
    init_script = """
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from core.models import Base

async def init():
    engine = create_async_engine("sqlite+aiosqlite:///./data/platform.db", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print("Database initialized")

asyncio.run(init())
"""
    
    try:
        result = subprocess.run(
            [python_cmd, "-c", init_script],
            capture_output=True,
            text=True,
            check=True
        )
        print_colored("  ✓ База данных инициализирована", Colors.GREEN)
        return True
    except Exception as e:
        print_colored(f"  ✗ Ошибка инициализации БД: {e}", Colors.RED)
        return False


def print_success_message():
    """Вывод сообщения об успешной установке"""
    print("\n" + "=" * 70)
    print_colored("🎉 УСТАНОВКА ЗАВЕРШЕНА УСПЕШНО!", Colors.BOLD + Colors.GREEN)
    print("=" * 70)
    
    print("\n📋 Для запуска используйте:\n")
    
    if platform.system() == 'Windows':
        print_colored("  Windows:", Colors.BOLD)
        print("    run.bat                    # Двойной клик или из командной строки")
        print("    или")
        print("    python run.py")
    else:
        print_colored("  Linux/macOS:", Colors.BOLD)
        print("    ./run.sh")
        print("    или")
        print("    python run.py")
    
    print("\n🌐 После запуска будет доступно:")
    print("    • API:           http://localhost:8000")
    print("    • API Docs:      http://localhost:8000/docs")
    print("    • Web Interface: frontend/index.html (открыть в браузере)")
    
    print("\n📚 Дополнительно:")
    print("    • README.md          - Полная документация")
    print("    • ARCHITECTURE.md    - Архитектура системы")
    print("    • examples/          - Примеры использования")
    
    print("\n" + "=" * 70)


def main():
    """Главная функция установки"""
    
    print("\n" + "=" * 70)
    print_colored("🚀 LOAD TESTING PLATFORM - АВТОМАТИЧЕСКАЯ УСТАНОВКА", Colors.BOLD + Colors.BLUE)
    print("=" * 70)
    print(f"\nОперационная система: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version.split()[0]}")
    print("\n" + "=" * 70 + "\n")
    
    total_steps = 9
    
    # Шаг 1: Проверка Python
    print_step(1, total_steps, "Проверка версии Python")
    if not check_python_version():
        sys.exit(1)
    
    # Шаг 2: Создание виртуального окружения
    print_step(2, total_steps, "Создание виртуального окружения")
    if not create_venv():
        sys.exit(1)
    
    # Шаг 3: Установка зависимостей
    print_step(3, total_steps, "Установка Python зависимостей")
    if not install_requirements():
        sys.exit(1)
    
    # Шаг 4: Установка Playwright
    print_step(4, total_steps, "Установка Playwright браузеров")
    if not install_playwright():
        print_colored("  ⚠ Playwright не установлен, но можно продолжить", Colors.YELLOW)
    
    # Шаг 5: Создание .env
    print_step(5, total_steps, "Создание конфигурационного файла .env")
    if not create_env_file():
        sys.exit(1)
    
    # Шаг 6: Генерация ключей
    print_step(6, total_steps, "Генерация ключей безопасности")
    if not generate_keys():
        print_colored("  ⚠ Ключи не сгенерированы, установите вручную", Colors.YELLOW)
    
    # Шаг 7: Создание директорий
    print_step(7, total_steps, "Создание рабочих директорий")
    create_directories()
    
    # Шаг 8: Инициализация БД
    print_step(8, total_steps, "Инициализация базы данных")
    if not init_database():
        print_colored("  ⚠ БД не инициализирована, запустите вручную", Colors.YELLOW)
    
    # Шаг 9: Готово!
    print_step(9, total_steps, "Финализация")
    print_colored("  ✓ Все компоненты установлены", Colors.GREEN)
    
    # Успех!
    print_success_message()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_colored("\n\n⚠ Установка прервана пользователем", Colors.YELLOW)
        sys.exit(1)
    except Exception as e:
        print_colored(f"\n\n✗ Критическая ошибка: {e}", Colors.RED)
        import traceback
        traceback.print_exc()
        sys.exit(1)
