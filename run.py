#!/usr/bin/env python3
"""
Универсальный запускальщик Load Testing Platform
Работает на Windows, Linux, macOS
"""

import os
import sys
import platform
import subprocess
from pathlib import Path


def print_header():
    """Вывод заголовка"""
    print("\n" + "=" * 70)
    print("🚀 LOAD TESTING PLATFORM")
    print("=" * 70)
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version.split()[0]}")
    print("=" * 70 + "\n")


def check_venv():
    """Проверка наличия виртуального окружения"""
    venv_path = Path("venv")
    
    if not venv_path.exists():
        print("❌ Виртуальное окружение не найдено!")
        print("\nСначала запустите установку:")
        print("  python setup.py")
        print("\nИли создайте окружение вручную:")
        print("  python -m venv venv")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    
    return True


def get_python_executable():
    """Получить путь к Python в виртуальном окружении"""
    if platform.system() == 'Windows':
        return Path("venv/Scripts/python.exe")
    else:
        return Path("venv/bin/python")


def check_env_file():
    """Проверка наличия .env файла"""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("⚠️  .env файл не найден")
        
        env_example = Path(".env.example")
        if env_example.exists():
            print("Создаю .env из .env.example...")
            with open(env_example, 'r') as f:
                content = f.read()
            with open(env_file, 'w') as f:
                f.write(content)
            print("✓ .env создан")
        else:
            print("❌ .env.example тоже не найден!")
            print("Создайте .env файл вручную")
            return False
    
    return True


def start_server():
    """Запуск сервера"""
    python_exe = get_python_executable()
    
    print("\n" + "=" * 70)
    print("Запуск сервера...")
    print("=" * 70 + "\n")
    
    print("📍 API:           http://localhost:8000")
    print("📍 API Docs:      http://localhost:8000/docs")
    print("📍 Health Check:  http://localhost:8000/health")
    print("📍 Web Interface: frontend/index.html (открыть в браузере)")
    
    print("\n" + "=" * 70)
    print("Нажмите Ctrl+C для остановки сервера")
    print("=" * 70 + "\n")
    
    try:
        # Запуск FastAPI приложения
        subprocess.run(
            [str(python_exe), "-m", "app.main"],
            check=True
        )
    except KeyboardInterrupt:
        print("\n\n⏹️  Сервер остановлен")
        sys.exit(0)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Ошибка запуска: {e}")
        print("\nПроверьте:")
        print("  1. Установлены ли все зависимости (python setup.py)")
        print("  2. Логи в папке logs/")
        print("  3. .env файл настроен правильно")
        sys.exit(1)


def open_browser():
    """Открыть браузер с интерфейсом (опционально)"""
    import webbrowser
    import time
    
    # Даём серверу время запуститься
    time.sleep(2)
    
    # Открываем API docs
    webbrowser.open('http://localhost:8000/docs')
    
    # Открываем web interface
    frontend_path = Path('frontend/index.html').absolute()
    if frontend_path.exists():
        webbrowser.open(f'file://{frontend_path}')


def main():
    """Главная функция"""
    print_header()
    
    # Проверки
    print("Проверка окружения...")
    check_venv()
    check_env_file()
    print("✓ Все проверки пройдены\n")
    
    # Опция автоматического открытия браузера
    if len(sys.argv) > 1 and sys.argv[1] == '--open-browser':
        import threading
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
    
    # Запуск
    start_server()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
