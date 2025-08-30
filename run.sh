#!/bin/bash

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚇 Запуск системы распознавания объектов московского метро${NC}"
echo "================================================================"

# Проверка наличия Python
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo -e "${RED}❌ Python не найден! Установите Python 3.8+${NC}"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

echo -e "${GREEN}✅ Python найден: $($PYTHON_CMD --version)${NC}"
echo

# Проверка наличия pip
if ! command -v pip3 &> /dev/null; then
    if ! command -v pip &> /dev/null; then
        echo -e "${RED}❌ pip не найден! Установите pip${NC}"
        exit 1
    else
        PIP_CMD="pip"
    fi
else
    PIP_CMD="pip3"
fi

# Установка зависимостей
echo -e "${YELLOW}📦 Устанавливаю зависимости...${NC}"
$PIP_CMD install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚠️ Ошибка установки зависимостей, продолжаю...${NC}"
    echo
fi

# Сделать скрипт запуска исполняемым
chmod +x run.py

# Запуск системы
echo -e "${BLUE}🚀 Запускаю систему...${NC}"
$PYTHON_CMD run.py
