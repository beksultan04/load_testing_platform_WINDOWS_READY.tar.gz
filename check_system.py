#!/usr/bin/env python3
"""
Скрипт диагностики системы Load Testing Platform
Проверяет все требования и зависимости
"""

import sys
import platform
import subprocess
from pathlib import Path


def print_header(text):
    """Красивый заголовок"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def check_item(name, check_func):
    """Проверка одного элемента"""
    try:
        result = check_func()
        if result:
            print(f"  ✓ {name}: OK")
            return True
        else:
            print(f"  ✗ {name}: FAILED")
            return False
    except Exception as e:
        print(f"  ✗ {name}: ERROR - {e}")
        return False


def check_python_version():
    """Проверка версии Python"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"    Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"    Python {version.major}.{version.minor}.{version.micro} (требуется 3.10+)")
        return False


def check_venv():
    """Проверка виртуального окружения"""
    venv_path = Path("venv")
    if venv_path.exists():
        print(f"    Найден: {venv_path.absolute()}")
        return True
    else:
        print("    Не найден")
        return False


def check_requirements():
    """Проверка установленных пакетов"""
    try:
        if platform.system() == 'Windows':
            pip_cmd = "venv\\Scripts\\pip.exe"
        else:
            pip_cmd = "venv/bin/pip"
        
        result = subprocess.run(
            [pip_cmd, "list"],
            capture_output=True,
            text=True,
            check=True
        )
        
        packages = result.stdout
        required = ['fastapi', 'playwright', 'sqlalchemy', 'uvicorn']
        
        missing = []
        for pkg in required:
            if pkg not in packages.lower():
                missing.append(pkg)
        
        if missing:
            print(f"    Отсутствуют пакеты: {', '.join(missing)}")
            return False
        else:
            print("    Все основные пакеты установлены")
            return True
    except Exception as e:
        print(f"    Ошибка проверки: {e}")
        return False


def check_playwright():
    """Проверка Playwright браузеров"""
    try:
        if platform.system() == 'Windows':
            python_cmd = "venv\\Scripts\\python.exe"
        else:
            python_cmd = "venv/bin/python"
        
        result = subprocess.run(
            [python_cmd, "-c", "from playwright.sync_api import sync_playwright; print('OK')"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if "OK" in result.stdout:
            print("    Playwright импортируется успешно")
            return True
        else:
            print("    Ошибка импорта Playwright")
            return False
    except Exception as e:
        print(f"    Ошибка: {e}")
        return False


def check_env_file():
    """Проверка .env файла"""
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
        
        if "your-secret" in content or "change-me" in content:
            print("    Существует, но содержит placeholder значения")
            print("    Запустите: python utils/generate_keys.py")
            return False
        else:
            print("    Существует и настроен")
            return True
    else:
        print("    Не найден")
        return False


def check_directories():
    """Проверка рабочих директорий"""
    required_dirs = [
        "storage/sessions",
        "storage/contexts",
        "storage/screenshots",
        "data",
        "logs"
    ]
    
    missing = []
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            missing.append(dir_path)
    
    if missing:
        print(f"    Отсутствуют директории: {', '.join(missing)}")
        return False
    else:
        print("    Все директории созданы")
        return True


def check_database():
    """Проверка базы данных"""
    db_file = Path("data/platform.db")
    if db_file.exists():
        size = db_file.stat().st_size
        print(f"    База данных существует ({size} байт)")
        return True
    else:
        print("    База данных не инициализирована")
        return False


def check_port():
    """Проверка доступности порта 8000"""
    import socket
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', 8000))
        sock.close()
        
        if result == 0:
            print("    Порт 8000 занят (сервер уже запущен?)")
            return False
        else:
            print("    Порт 8000 свободен")
            return True
    except Exception as e:
        print(f"    Ошибка проверки порта: {e}")
        return True  # Считаем что свободен


def provide_recommendations(results):
    """Рекомендации по исправлению проблем"""
    print_header("РЕКОМЕНДАЦИИ")
    
    if not results['Python']:
        print("\n❌ КРИТИЧНО: Установите Python 3.10+")
        print("   Скачайте с https://www.python.org/downloads/")
        print("   При установке отметьте 'Add Python to PATH'")
    
    if not results['Virtual Environment']:
        print("\n⚠️  Виртуальное окружение не создано")
        print("   Запустите: python setup.py")
        print("   Или вручную: python -m venv venv")
    
    if not results['Requirements']:
        print("\n⚠️  Зависимости не установлены")
        print("   Запустите: python setup.py")
        print("   Или вручную: pip install -r requirements.txt")
    
    if not results['Playwright']:
        print("\n⚠️  Playwright не установлен")
        print("   Запустите: playwright install chromium")
    
    if not results['.env File']:
        print("\n⚠️  Конфигурация не настроена")
        print("   1. Скопируйте: copy .env.example .env")
        print("   2. Сгенерируйте ключи: python utils/generate_keys.py")
        print("   3. Добавьте ключи в .env")
    
    if not results['Directories']:
        print("\n⚠️  Рабочие директории не созданы")
        print("   Запустите: python setup.py")
    
    if not results['Database']:
        print("\n⚠️  База данных не инициализирована")
        print("   Запустите: python utils/init_db.py")
    
    # Если все ОК
    if all(results.values()):
        print("\n✅ ВСЁ ГОТОВО К ЗАПУСКУ!")
        print("\n   Для запуска сервера используйте:")
        if platform.system() == 'Windows':
            print("     - run.bat")
            print("     - START_SERVER.bat")
        print("     - python run.py")


def main():
    """Главная функция"""
    print_header("ДИАГНОСТИКА СИСТЕМЫ")
    
    print(f"\nОперационная система: {platform.system()} {platform.release()}")
    print(f"Архитектура: {platform.machine()}")
    print(f"Рабочая директория: {Path.cwd()}")
    
    print_header("ПРОВЕРКА КОМПОНЕНТОВ")
    
    results = {}
    
    # Проверки
    results['Python'] = check_item("Python 3.10+", check_python_version)
    results['Virtual Environment'] = check_item("Виртуальное окружение", check_venv)
    
    if results['Virtual Environment']:
        results['Requirements'] = check_item("Python пакеты", check_requirements)
        results['Playwright'] = check_item("Playwright", check_playwright)
    else:
        results['Requirements'] = False
        results['Playwright'] = False
    
    results['.env File'] = check_item("Конфигурация (.env)", check_env_file)
    results['Directories'] = check_item("Рабочие директории", check_directories)
    results['Database'] = check_item("База данных", check_database)
    results['Port 8000'] = check_item("Порт 8000", check_port)
    
    # Статистика
    print_header("РЕЗУЛЬТАТЫ")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print(f"\n  Пройдено проверок: {passed}/{total}")
    
    if passed == total:
        print("  Статус: ✅ ВСЁ ГОТОВО")
    elif passed >= total * 0.7:
        print("  Статус: ⚠️  ПОЧТИ ГОТОВО (есть небольшие проблемы)")
    else:
        print("  Статус: ❌ ТРЕБУЕТСЯ НАСТРОЙКА")
    
    # Рекомендации
    provide_recommendations(results)
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПроверка прервана")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nОшибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
