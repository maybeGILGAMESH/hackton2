#!/usr/bin/env python3
"""
Скрипт для тестирования системы распознавания объектов московского метро
"""

import requests
import json
import time
import os
from pathlib import Path
import random

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_IMAGES_DIR = "dataset/images"

def test_api_health():
    """Тест доступности API"""
    print("🔍 Тестирую доступность API...")
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=10)
        if response.status_code == 200:
            print("✅ API доступен")
            return True
        else:
            print(f"❌ API недоступен, статус: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Не удается подключиться к API")
        return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_get_objects():
    """Тест получения каталога объектов"""
    print("📚 Тестирую получение каталога объектов...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/objects", timeout=10)
        if response.status_code == 200:
            objects = response.json()["objects"]
            print(f"✅ Получено {len(objects)} объектов")
            return True
        else:
            print(f"❌ Ошибка получения объектов: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_get_stats():
    """Тест получения статистики"""
    print("📊 Тестирую получение статистики...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats", timeout=10)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Статистика: {stats['total_objects']} объектов, устройство: {stats['device']}")
            return True
        else:
            print(f"❌ Ошибка получения статистики: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_recognition_with_sample_image():
    """Тест распознавания с тестовым изображением"""
    print("🖼️ Тестирую распознавание объекта...")
    
    # Find a test image
    test_image_path = None
    for obj_dir in Path(TEST_IMAGES_DIR).iterdir():
        if obj_dir.is_dir():
            for img_file in obj_dir.iterdir():
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                    test_image_path = img_file
                    break
            if test_image_path:
                break
    
    if not test_image_path:
        print("❌ Не найдены тестовые изображения")
        return False
    
    print(f"📸 Использую тестовое изображение: {test_image_path.name}")
    
    try:
        with open(test_image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{API_BASE_URL}/api/recognize",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            result = response.json()
            if result["success"]:
                print(f"✅ Объект распознан! ID: {result['object_id']}, уверенность: {result['confidence']:.2%}")
                return True
            else:
                print(f"⚠️ Объект не распознан: {result['message']}")
                return False
        else:
            print(f"❌ Ошибка распознавания: {response.status_code}")
            print(f"Ответ: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def test_multiple_images():
    """Тест распознавания нескольких изображений"""
    print("🔄 Тестирую распознавание нескольких изображений...")
    
    test_images = []
    for obj_dir in Path(TEST_IMAGES_DIR).iterdir():
        if obj_dir.is_dir():
            for img_file in obj_dir.iterdir():
                if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                    test_images.append(img_file)
                    if len(test_images) >= 5:  # Test with 5 images
                        break
            if len(test_images) >= 5:
                break
    
    if not test_images:
        print("❌ Не найдены тестовые изображения")
        return False
    
    print(f"📸 Тестирую с {len(test_images)} изображениями...")
    
    success_count = 0
    total_time = 0
    
    for i, img_path in enumerate(test_images, 1):
        print(f"  {i}/{len(test_images)}: {img_path.name}")
        
        try:
            start_time = time.time()
            with open(img_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{API_BASE_URL}/api/recognize",
                    files=files,
                    timeout=30
                )
            
            processing_time = time.time() - start_time
            total_time += processing_time
            
            if response.status_code == 200:
                result = response.json()
                if result["success"]:
                    print(f"    ✅ Успех! ID: {result['object_id']}, время: {processing_time:.2f}с")
                    success_count += 1
                else:
                    print(f"    ⚠️ Не распознан: {result['message']}")
            else:
                print(f"    ❌ Ошибка: {response.status_code}")
                
        except Exception as e:
            print(f"    ❌ Ошибка: {e}")
    
    success_rate = (success_count / len(test_images)) * 100
    avg_time = total_time / len(test_images)
    
    print(f"📊 Результаты: {success_count}/{len(test_images)} успешных ({success_rate:.1f}%)")
    print(f"⏱️ Среднее время обработки: {avg_time:.2f}с")
    
    return success_rate >= 80  # At least 80% success rate

def run_all_tests():
    """Запуск всех тестов"""
    print("🚇 Запуск тестирования системы распознавания объектов московского метро")
    print("=" * 70)
    
    tests = [
        ("Проверка доступности API", test_api_health),
        ("Получение каталога объектов", test_get_objects),
        ("Получение статистики", test_get_stats),
        ("Тест распознавания", test_recognition_with_sample_image),
        ("Тест множественных изображений", test_multiple_images)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}")
        print("-" * 50)
        
        try:
            result = test_func()
            results.append((test_name, result))
            time.sleep(1)  # Small delay between tests
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("📋 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print(f"{test_name}: {status}")
    
    print(f"\n🎯 Итоговый результат: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно! Система работает корректно.")
        return True
    else:
        print("⚠️ Некоторые тесты не пройдены. Проверьте настройки системы.")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Тестирование прервано пользователем")
        exit(1)
    except Exception as e:
        print(f"\n💥 Критическая ошибка: {e}")
        exit(1)
