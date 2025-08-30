#!/usr/bin/env python3
"""
Улучшенный скрипт для запуска системы распознавания объектов московского метро
Включает поддержку админ-панели и улучшенное управление процессами
"""

import subprocess
import time
import sys
import os
import signal
import threading
from pathlib import Path
import requests
import json

class MetroSystemManager:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.admin_process = None
        self.running = False
        
        # Configuration
        self.backend_port = 8000
        self.frontend_port = 8501
        self.admin_port = 8502
        
        # Colors for output
        self.colors = {
            'red': '\033[91m',
            'green': '\033[92m',
            'yellow': '\033[93m',
            'blue': '\033[94m',
            'purple': '\033[95m',
            'cyan': '\033[96m',
            'white': '\033[97m',
            'reset': '\033[0m',
            'bold': '\033[1m'
        }
    
    def print_colored(self, text, color='white', bold=False):
        """Print colored text"""
        color_code = self.colors.get(color, self.colors['white'])
        bold_code = self.colors['bold'] if bold else ''
        reset_code = self.colors['reset']
        print(f"{bold_code}{color_code}{text}{reset_code}")
    
    def print_header(self):
        """Print system header"""
        self.print_colored("=" * 80, 'cyan', True)
        self.print_colored("🚇 СИСТЕМА РАСПОЗНАВАНИЯ ОБЪЕКТОВ МОСКОВСКОГО МЕТРО", 'blue', True)
        self.print_colored("=" * 80, 'cyan', True)
        self.print_colored("Улучшенная версия с админ-панелью и мониторингом", 'yellow')
        self.print_colored("=" * 80, 'cyan')
        print()
    
    def check_dependencies(self):
        """Check if all required files exist"""
        self.print_colored("🔍 Проверяю зависимости...", 'blue')
        
        required_files = [
            "rag_searcher.py",
            "main.py", 
            "frontend.py",
            "admin_panel.py",
            "main_interface.py",
            "metro_objects.json",
            "index.faiss",
            "index.pkl"
        ]
        
        missing_files = []
        for file in required_files:
            if not Path(file).exists():
                missing_files.append(file)
        
        if missing_files:
            self.print_colored(f"❌ Отсутствуют необходимые файлы: {', '.join(missing_files)}", 'red')
            return False
        
        self.print_colored("✅ Все необходимые файлы найдены", 'green')
        return True
    
    def install_requirements(self):
        """Install Python requirements"""
        self.print_colored("📦 Устанавливаю зависимости...", 'blue')
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                check=True, 
                capture_output=True,
                text=True
            )
            self.print_colored("✅ Зависимости установлены", 'green')
            return True
        except subprocess.CalledProcessError as e:
            self.print_colored(f"❌ Ошибка установки зависимостей: {e}", 'red')
            self.print_colored("⚠️ Продолжаю без установки зависимостей...", 'yellow')
            return False
    
    def start_backend(self):
        """Start backend server"""
        self.print_colored("🚀 Запускаю backend сервер...", 'blue')
        
        try:
            # Start backend in background
            self.backend_process = subprocess.Popen(
                [sys.executable, "main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for server to start
            time.sleep(3)
            
            # Check if server is running
            if self.check_service_health(f"http://localhost:{self.backend_port}"):
                self.print_colored(f"✅ Backend сервер запущен на http://localhost:{self.backend_port}", 'green')
                return True
            else:
                self.print_colored("❌ Не удалось запустить backend сервер", 'red')
                self.backend_process.terminate()
                return False
                
        except Exception as e:
            self.print_colored(f"❌ Ошибка запуска backend: {e}", 'red')
            return False
    
    def start_frontend(self):
        """Start main frontend"""
        self.print_colored("🌐 Запускаю основной frontend...", 'blue')
        
        try:
            self.frontend_process = subprocess.Popen(
                [
                    sys.executable, "-m", "streamlit", "run", "main_interface.py",
                    "--server.port", str(self.frontend_port),
                    "--server.headless", "true"
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for frontend to start
            time.sleep(5)
            
            if self.check_service_health(f"http://localhost:{self.frontend_port}"):
                self.print_colored(f"✅ Основной frontend запущен на http://localhost:{self.frontend_port}", 'green')
                return True
            else:
                self.print_colored("❌ Не удалось запустить основной frontend", 'red')
                self.frontend_process.terminate()
                return False
                
        except Exception as e:
            self.print_colored(f"❌ Ошибка запуска frontend: {e}", 'red')
            return False
    
    def start_admin_panel(self):
        """Start admin panel"""
        self.print_colored("⚙️ Запускаю админ-панель...", 'blue')
        
        try:
            self.admin_process = subprocess.Popen(
                [
                    sys.executable, "-m", "streamlit", "run", "admin_panel.py",
                    "--server.port", str(self.admin_port),
                    "--server.headless", "true"
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for admin panel to start
            time.sleep(5)
            
            if self.check_service_health(f"http://localhost:{self.admin_port}"):
                self.print_colored(f"✅ Админ-панель запущена на http://localhost:{self.admin_port}", 'green')
                return True
            else:
                self.print_colored("❌ Не удалось запустить админ-панель", 'red')
                self.admin_process.terminate()
                return False
                
        except Exception as e:
            self.print_colored(f"❌ Ошибка запуска админ-панели: {e}", 'red')
            return False
    
    def check_service_health(self, url, timeout=10):
        """Check if service is healthy"""
        try:
            response = requests.get(url, timeout=timeout)
            return response.status_code == 200
        except:
            return False
    
    def monitor_processes(self):
        """Monitor running processes"""
        while self.running:
            try:
                # Check backend
                if self.backend_process and self.backend_process.poll() is not None:
                    self.print_colored("⚠️ Backend сервер остановился", 'yellow')
                    self.backend_process = None
                
                # Check frontend
                if self.frontend_process and self.frontend_process.poll() is not None:
                    self.print_colored("⚠️ Основной frontend остановился", 'yellow')
                    self.frontend_process = None
                
                # Check admin panel
                if self.admin_process and self.admin_process.poll() is not None:
                    self.print_colored("⚠️ Админ-панель остановилась", 'yellow')
                    self.admin_process = None
                
                time.sleep(5)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.print_colored(f"⚠️ Ошибка мониторинга: {e}", 'yellow')
    
    def show_status(self):
        """Show current system status"""
        self.print_colored("\n📊 СТАТУС СИСТЕМЫ", 'cyan', True)
        self.print_colored("-" * 50, 'cyan')
        
        # Backend status
        backend_status = "🟢 Работает" if self.backend_process and self.backend_process.poll() is None else "🔴 Остановлен"
        self.print_colored(f"Backend (порт {self.backend_port}): {backend_status}", 'white')
        
        # Frontend status
        frontend_status = "🟢 Работает" if self.frontend_process and self.frontend_process.poll() is None else "🔴 Остановлен"
        self.print_colored(f"Frontend (порт {self.frontend_port}): {frontend_status}", 'white')
        
        # Admin panel status
        admin_status = "🟢 Работает" if self.admin_process and self.admin_process.poll() is None else "🔴 Остановлен"
        self.print_colored(f"Админ-панель (порт {self.admin_port}): {admin_status}", 'white')
        
        # Service health
        self.print_colored("\n🔍 Проверка доступности сервисов:", 'cyan')
        backend_health = "🟢 Доступен" if self.check_service_health(f"http://localhost:{self.backend_port}") else "🔴 Недоступен"
        frontend_health = "🟢 Доступен" if self.check_service_health(f"http://localhost:{self.frontend_port}") else "🔴 Недоступен"
        admin_health = "🟢 Доступен" if self.check_service_health(f"http://localhost:{self.admin_port}") else "🔴 Недоступен"
        
        self.print_colored(f"Backend API: {backend_health}", 'white')
        self.print_colored(f"Frontend: {frontend_health}", 'white')
        self.print_colored(f"Админ-панель: {admin_health}", 'white')
    
    def show_help(self):
        """Show help information"""
        self.print_colored("\n📖 СПРАВКА ПО КОМАНДАМ", 'cyan', True)
        self.print_colored("-" * 50, 'cyan')
        self.print_colored("status  - Показать статус системы", 'white')
        self.print_colored("restart - Перезапустить все сервисы", 'white')
        self.print_colored("logs    - Показать логи сервисов", 'white')
        self.print_colored("help    - Показать эту справку", 'white')
        self.print_colored("quit    - Выйти из системы", 'white')
    
    def show_logs(self):
        """Show service logs"""
        self.print_colored("\n📋 ЛОГИ СЕРВИСОВ", 'cyan', True)
        self.print_colored("-" * 50, 'cyan')
        
        if self.backend_process:
            self.print_colored("Backend логи:", 'yellow')
            try:
                stdout, stderr = self.backend_process.communicate(timeout=1)
                if stdout:
                    print(stdout[-500:])  # Last 500 characters
                if stderr:
                    print("Ошибки:", stderr[-500:])
            except:
                pass
        
        if self.frontend_process:
            self.print_colored("Frontend логи:", 'yellow')
            try:
                stdout, stderr = self.frontend_process.communicate(timeout=1)
                if stdout:
                    print(stdout[-500:])
                if stderr:
                    print("Ошибки:", stderr[-500:])
            except:
                pass
    
    def restart_services(self):
        """Restart all services"""
        self.print_colored("🔄 Перезапускаю все сервисы...", 'yellow')
        
        # Stop all services
        self.stop_all_services()
        
        # Wait a bit
        time.sleep(2)
        
        # Start all services again
        success = True
        success &= self.start_backend()
        success &= self.start_frontend()
        success &= self.start_admin_panel()
        
        if success:
            self.print_colored("✅ Все сервисы успешно перезапущены", 'green')
        else:
            self.print_colored("⚠️ Некоторые сервисы не удалось перезапустить", 'yellow')
    
    def stop_all_services(self):
        """Stop all running services"""
        if self.backend_process:
            self.backend_process.terminate()
            self.backend_process = None
        
        if self.frontend_process:
            self.frontend_process.terminate()
            self.frontend_process = None
        
        if self.admin_process:
            self.admin_process.terminate()
            self.admin_process = None
        
        self.print_colored("🛑 Все сервисы остановлены", 'yellow')
    
    def run(self):
        """Main run method"""
        self.print_header()
        
        # Check dependencies
        if not self.check_dependencies():
            self.print_colored("❌ Критические зависимости не найдены. Выход.", 'red')
            return False
        
        # Install requirements
        self.install_requirements()
        
        # Start services
        success = True
        success &= self.start_backend()
        success &= self.start_frontend()
        success &= self.start_admin_panel()
        
        if not success:
            self.print_colored("❌ Не удалось запустить все сервисы", 'red')
            return False
        
        # Show success message
        self.print_colored("\n🎉 СИСТЕМА УСПЕШНО ЗАПУЩЕНА!", 'green', True)
        self.print_colored("=" * 80, 'cyan')
        self.print_colored(f"📱 Основной интерфейс: http://localhost:{self.frontend_port}", 'white')
        self.print_colored(f"⚙️ Админ-панель: http://localhost:{self.admin_port}", 'white')
        self.print_colored(f"🔧 Backend API: http://localhost:{self.backend_port}", 'white')
        self.print_colored(f"📚 API документация: http://localhost:{self.backend_port}/docs", 'white')
        self.print_colored("=" * 80, 'cyan')
        self.print_colored("\n💡 Введите 'help' для просмотра доступных команд", 'yellow')
        self.print_colored("🛑 Для остановки введите 'quit' или нажмите Ctrl+C", 'yellow')
        
        # Start monitoring in background
        self.running = True
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()
        
        # Main command loop
        try:
            while True:
                try:
                    command = input("\n🚇 Введите команду: ").strip().lower()
                    
                    if command == 'status':
                        self.show_status()
                    elif command == 'restart':
                        self.restart_services()
                    elif command == 'logs':
                        self.show_logs()
                    elif command == 'help':
                        self.show_help()
                    elif command == 'quit':
                        break
                    else:
                        self.print_colored("❓ Неизвестная команда. Введите 'help' для справки.", 'yellow')
                        
                except KeyboardInterrupt:
                    break
                except EOFError:
                    break
                except Exception as e:
                    self.print_colored(f"❌ Ошибка обработки команды: {e}", 'red')
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        self.print_colored("\n🛑 Останавливаю систему...", 'yellow')
        
        self.running = False
        self.stop_all_services()
        
        self.print_colored("✅ Система остановлена", 'green')
        self.print_colored("👋 До свидания!", 'cyan')

def main():
    """Main entry point"""
    try:
        manager = MetroSystemManager()
        manager.run()
    except KeyboardInterrupt:
        print("\n🛑 Завершение работы...")
    except Exception as e:
        print(f"\n💥 Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
