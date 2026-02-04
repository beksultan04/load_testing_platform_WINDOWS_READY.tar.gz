@echo off
chcp 65001 >nul
REM Load Testing Platform - Windows Launcher

echo ====================================
echo Load Testing Platform
echo ====================================
echo.

REM Проверка виртуального окружения
if not exist "venv\" (
    echo [ERROR] Виртуальное окружение не найдено!
    echo Сначала запустите: python setup.py
    echo.
    pause
    exit /b 1
)

REM Активация виртуального окружения
echo [INFO] Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Проверка .env файла
if not exist ".env" (
    echo [WARNING] .env файл не найден, используется .env.example
    copy .env.example .env >nul
)

REM Запуск сервера
echo.
echo ====================================
echo Запуск сервера...
echo ====================================
echo.
echo API будет доступен на: http://localhost:8000
echo Web интерфейс: frontend\index.html
echo.
echo Нажмите Ctrl+C для остановки
echo.

python -m app.main

REM При ошибке
if errorlevel 1 (
    echo.
    echo [ERROR] Ошибка запуска!
    echo Проверьте логи в папке logs\
    echo.
    pause
)
