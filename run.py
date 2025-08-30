#!/usr/bin/env python3
"""
Скрипт для запуска системы распознавания объектов московского метро
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def check_dependencies():
    """Проверка наличия необходимых файлов"""
    required_files = [
        "rag_searcher.py",
        "main.py", 
        "frontend.py",
        "metro_objects.json",
        "index.faiss",
        "index.pkl"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Отсутствуют необходимые файлы: {', '.join(missing_files)}")
        return False
    
    print("✅ Все необходимые файлы найдены")
    return True

def install_requirements():
    """Установка зависимостей"""
    print("📦 Устанавливаю зависимости...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Зависимости установлены")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка установки зависимостей: {e}")
        return False

def start_backend():
    """Запуск backend сервера"""
    print("🚀 Запускаю backend сервер...")
    try:
        # Start backend in background
        backend_process = subprocess.Popen(
            [sys.executable, "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a bit for server to start
        time.sleep(3)
        
        # Check if server is running
        import requests
        try:
            response = requests.get("http://localhost:8000/", timeout=5)
            if response.status_code == 200:
                print("✅ Backend сервер запущен на http://localhost:8000")
                return backend_process
        except:
            pass
        
        print("❌ Не удалось запустить backend сервер")
        backend_process.terminate()
        return None
        
    except Exception as e:
        print(f"❌ Ошибка запуска backend: {e}")
        return None

def start_frontend():
    """Запуск frontend"""
    print("🌐 Запускаю frontend...")
    try:
        frontend_process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "frontend.py", "--server.port", "8501"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a bit for frontend to start
        time.sleep(5)
        
        print("✅ Frontend запущен на http://localhost:8501")
        return frontend_process
        
    except Exception as e:
        print(f"❌ Ошибка запуска frontend: {e}")
        return None

def main():
    print("🚇 Запуск системы распознавания объектов московского метро")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("⚠️ Продолжаю без установки зависимостей...")
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        sys.exit(1)
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("❌ Ошибка запуска frontend, но backend работает")
        print("Frontend доступен по адресу: http://localhost:8000")
    
    print("\n🎉 Система запущена!")
    print("📱 Frontend: http://localhost:8501")
    print("🔧 Backend API: http://localhost:8000")
    print("📚 API документация: http://localhost:8000/docs")
    print("\nДля остановки нажмите Ctrl+C")
    
    try:
        # Keep processes running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Останавливаю систему...")
        
        if frontend_process:
            frontend_process.terminate()
            print("✅ Frontend остановлен")
        
        if backend_process:
            backend_process.terminate()
            print("✅ Backend остановлен")
        
        print("👋 Система остановлена")

if __name__ == "__main__":
    main()
