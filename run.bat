@echo off
chcp 65001 >nul
title Система распознавания объектов московского метро

echo 🚇 Запуск системы распознавания объектов московского метро
echo ================================================================

REM Проверка наличия Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден! Установите Python 3.8+ и добавьте в PATH
    pause
    exit /b 1
)

echo ✅ Python найден
echo.

REM Установка зависимостей
echo 📦 Устанавливаю зависимости...
pip install -r requirements.txt
if errorlevel 1 (
    echo ⚠️ Ошибка установки зависимостей, продолжаю...
    echo.
)

REM Запуск системы
echo 🚀 Запускаю систему...
python run.py

pause
