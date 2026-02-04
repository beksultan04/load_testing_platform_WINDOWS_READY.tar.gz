@echo off
chcp 65001 >nul
REM ===================================================================
REM Load Testing Platform - Автоматический установщик для Windows
REM ===================================================================

title Load Testing Platform - Установка

echo.
echo ====================================================================
echo    LOAD TESTING PLATFORM - АВТОМАТИЧЕСКАЯ УСТАНОВКА
echo ====================================================================
echo.

REM Проверка Python
echo [1/3] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python не найден!
    echo.
    echo Пожалуйста, установите Python 3.10+ с https://www.python.org/downloads/
    echo При установке отметьте "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

python --version
echo [OK] Python найден
echo.

REM Запуск автоматической установки
echo [2/3] Запуск автоматической установки...
echo Это может занять 3-5 минут, пожалуйста подождите...
echo.

python setup.py

if errorlevel 1 (
    echo.
    echo [ERROR] Установка завершилась с ошибками!
    echo.
    pause
    exit /b 1
)

echo.
echo [3/3] Создание ярлыка запуска...

REM Создаём простой ярлык (текстовый файл с инструкциями)
echo @echo off > START_SERVER.bat
echo python run.py >> START_SERVER.bat
echo pause >> START_SERVER.bat

echo [OK] Ярлык создан: START_SERVER.bat
echo.

REM Финальное сообщение
echo ====================================================================
echo    УСТАНОВКА ЗАВЕРШЕНА УСПЕШНО!
echo ====================================================================
echo.
echo Для запуска сервера:
echo   1. Дважды кликните на START_SERVER.bat
echo   2. Или запустите: run.bat
echo   3. Или запустите: python run.py
echo.
echo После запуска откройте в браузере:
echo   - http://localhost:8000/docs  (API документация)
echo   - frontend\index.html          (Web интерфейс)
echo.
echo ====================================================================
echo.
pause
