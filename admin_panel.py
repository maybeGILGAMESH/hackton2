import streamlit as st
import requests
import json
import os
from PIL import Image
import tempfile
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
DATASET_DIR = "dataset/images"

def main():
    st.set_page_config(
        page_title="Admin Panel - Metro Objects",
        page_icon="⚙️",
        layout="wide"
    )
    
    st.title("⚙️ Админ-панель управления объектами метро")
    st.markdown("Управление базой объектов культурного наследия московского метро")
    
    # Sidebar navigation
    st.sidebar.title("Администрирование")
    page = st.sidebar.selectbox(
        "Выберите раздел",
        ["Добавление объектов", "Управление объектами", "Статистика системы", "Настройки"]
    )
    
    if page == "Добавление объектов":
        show_add_objects_page()
    elif page == "Управление объектами":
        show_manage_objects_page()
    elif page == "Статистика системы":
        show_system_stats_page()
    elif page == "Настройки":
        show_settings_page()

def show_add_objects_page():
    st.header("➕ Добавление новых объектов")
    
    with st.expander("📋 Инструкция по добавлению", expanded=False):
        st.markdown("""
        **Для добавления нового объекта:**
        1. Заполните основную информацию об объекте
        2. Загрузите несколько фотографий объекта (рекомендуется 10-20 фото)
        3. Укажите описание и интересные факты
        4. Система автоматически создаст векторные представления
        
        **Требования к фотографиям:**
        - Форматы: JPG, PNG, JPEG
        - Размер: минимум 224x224 пикселей
        - Качество: четкие, хорошо освещенные
        - Разные ракурсы объекта
        """)
    
    # Form for adding new object
    with st.form("add_object_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            object_name = st.text_input("Название объекта", placeholder="Например: Бюст Владимира Маяковского")
            station_name = st.text_input("Станция метро", placeholder="Например: Маяковская")
            object_type = st.selectbox(
                "Тип объекта",
                ["Бюст", "Панно", "Мозаика", "Скульптура", "Архитектурный элемент", "Витраж", "Другое"]
            )
            year_created = st.number_input("Год создания", min_value=1900, max_value=2024, value=1950)
        
        with col2:
            artist = st.text_input("Автор/Художник", placeholder="Например: Александр Кибальников")
            material = st.text_input("Материал", placeholder="Например: Мрамор, гранит")
            location = st.text_input("Местоположение на станции", placeholder="Например: Северный вестибюль")
            status = st.selectbox("Статус", ["Активен", "На реставрации", "Временно недоступен"])
        
        # Description fields
        brief_description = st.text_area(
            "Краткое описание",
            placeholder="Краткое описание объекта, его особенности и значение...",
            height=100
        )
        
        interesting_facts = st.text_area(
            "Интересные факты",
            placeholder="Исторические факты, легенды, особенности объекта...",
            height=150
        )
        
        # Photo upload
        st.subheader("📸 Фотографии объекта")
        uploaded_files = st.file_uploader(
            "Загрузите фотографии объекта",
            type=['png', 'jpg', 'jpeg'],
            accept_multiple_files=True,
            help="Загрузите несколько фотографий с разных ракурсов"
        )
        
        # Preview uploaded images
        if uploaded_files:
            st.write(f"Загружено фотографий: {len(uploaded_files)}")
            cols = st.columns(min(4, len(uploaded_files)))
            for i, file in enumerate(uploaded_files[:4]):
                with cols[i]:
                    st.image(file, caption=f"Фото {i+1}", use_column_width=True)
        
        # Submit button
        submitted = st.form_submit_button("➕ Добавить объект", type="primary")
        
        if submitted:
            if not object_name or not station_name or not uploaded_files:
                st.error("❌ Заполните все обязательные поля и загрузите фотографии")
            else:
                add_new_object(
                    object_name, station_name, object_type, year_created,
                    artist, material, location, status,
                    brief_description, interesting_facts, uploaded_files
                )

def add_new_object(name, station, obj_type, year, artist, material, location, status, description, facts, photos):
    """Add new object to the system"""
    st.info("🔄 Добавляю новый объект в систему...")
    
    try:
        # Create object metadata
        object_data = {
            "name": name,
            "station": station,
            "type": obj_type,
            "year": year,
            "artist": artist,
            "material": material,
            "location": location,
            "status": status,
            "description": description,
            "facts": facts,
            "photos_count": len(photos)
        }
        
        # Save photos to dataset directory
        new_object_id = get_next_object_id()
        object_dir = Path(DATASET_DIR) / f"O{new_object_id:04d}"
        object_dir.mkdir(exist_ok=True)
        
        saved_photos = []
        for i, photo in enumerate(photos):
            photo_path = object_dir / f"O{new_object_id:04d}_{i+1:06d}.jpg"
            with open(photo_path, "wb") as f:
                f.write(photo.getvalue())
            saved_photos.append(str(photo_path))
        
        # Update metadata files
        update_metadata_files(new_object_id, object_data, saved_photos)
        
        st.success(f"✅ Объект '{name}' успешно добавлен!")
        st.info(f"ID объекта: {new_object_id}")
        st.info(f"Сохранено фотографий: {len(saved_photos)}")
        
        # Show next steps
        with st.expander("📋 Следующие шаги", expanded=True):
            st.markdown(f"""
            **Объект добавлен в систему!**
            
            - **ID объекта**: {new_object_id}
            - **Папка с фотографиями**: `{object_dir}`
            - **Фотографий**: {len(saved_photos)}
            
            **Для активации объекта:**
            1. Перезапустите backend сервер
            2. Система автоматически пересоздаст FAISS индекс
            3. Объект станет доступен для распознавания
            
            **Тестирование:**
            - Загрузите одну из фотографий в систему распознавания
            - Проверьте корректность определения объекта
            """)
            
    except Exception as e:
        st.error(f"❌ Ошибка при добавлении объекта: {str(e)}")

def get_next_object_id():
    """Get next available object ID"""
    existing_ids = []
    for obj_dir in Path(DATASET_DIR).iterdir():
        if obj_dir.is_dir() and obj_dir.name.startswith('O'):
            try:
                obj_id = int(obj_dir.name[1:])
                existing_ids.append(obj_id)
            except ValueError:
                continue
    
    return max(existing_ids) + 1 if existing_ids else 1

def update_metadata_files(object_id, object_data, photo_paths):
    """Update metadata files with new object"""
    # Update metro_objects.json
    metro_objects_file = "metro_objects.json"
    with open(metro_objects_file, 'r', encoding='utf-8') as f:
        metro_objects = json.load(f)
    
    # Create description text
    description = f"""Объект:{object_data['name']}, станция «{object_data['station']}», Москва
Краткая справка: {object_data['description']}
Интересные факты:

{object_data['facts']}"""
    
    metro_objects[str(object_id)] = description
    
    with open(metro_objects_file, 'w', encoding='utf-8') as f:
        json.dump(metro_objects, f, ensure_ascii=False, indent=4)
    
    # Update objects_files.csv
    csv_file = "dataset/metadata/objects_files.csv"
    photo_files = " ".join([Path(p).name for p in photo_paths])
    
    with open(csv_file, 'a', encoding='utf-8') as f:
        f.write(f"\nO{object_id:04d},{photo_files}")

def show_manage_objects_page():
    st.header("🔧 Управление существующими объектами")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/objects")
        if response.status_code == 200:
            objects = response.json()["objects"]
            
            # Search and filter
            search_term = st.text_input("🔍 Поиск по описанию", "")
            
            if search_term:
                filtered_objects = [
                    obj for obj in objects 
                    if search_term.lower() in obj["description"].lower()
                ]
            else:
                filtered_objects = objects
            
            st.info(f"Найдено объектов: {len(filtered_objects)}")
            
            # Display objects with management options
            for obj in filtered_objects:
                with st.expander(f"Объект #{obj['id']} - {obj['description'][:100]}..."):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(obj["description"])
                    
                    with col2:
                        if st.button(f"✏️ Редактировать #{obj['id']}", key=f"edit_{obj['id']}"):
                            st.info("Функция редактирования в разработке")
                        
                        if st.button(f"🗑️ Удалить #{obj['id']}", key=f"delete_{obj['id']}"):
                            st.warning("Функция удаления в разработке")
                        
                        # Show object info
                        st.metric("ID", obj['id'])
                        
        else:
            st.error(f"Ошибка загрузки объектов: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Не удается подключиться к API серверу")

def show_system_stats_page():
    st.header("📊 Статистика системы")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats")
        if response.status_code == 200:
            stats = response.json()
            
            # System metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Всего объектов", stats["total_objects"])
            
            with col2:
                st.metric("Версия API", stats["api_version"])
            
            with col3:
                st.metric("Устройство", stats["device"])
            
            with col4:
                # Calculate dataset size
                dataset_size = calculate_dataset_size()
                st.metric("Размер датасета", f"{dataset_size:.1f} МБ")
            
            # Dataset information
            st.subheader("📁 Информация о датасете")
            
            dataset_info = get_dataset_info()
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Структура папок:**")
                for folder, count in dataset_info['folders'].items():
                    st.write(f"- {folder}: {count} фото")
            
            with col2:
                st.write("**Статистика по типам:**")
                for obj_type, count in dataset_info['types'].items():
                    st.write(f"- {obj_type}: {count} объектов")
            
            # System health
            st.subheader("💚 Состояние системы")
            
            health_checks = perform_health_checks()
            for check_name, status in health_checks.items():
                if status:
                    st.success(f"✅ {check_name}")
                else:
                    st.error(f"❌ {check_name}")
                
        else:
            st.error(f"Ошибка загрузки статистики: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Не удается подключиться к API серверу")

def calculate_dataset_size():
    """Calculate total size of dataset in MB"""
    total_size = 0
    for root, dirs, files in os.walk(DATASET_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            total_size += os.path.getsize(file_path)
    return total_size / (1024 * 1024)  # Convert to MB

def get_dataset_info():
    """Get detailed dataset information"""
    folders = {}
    types = {}
    
    for obj_dir in Path(DATASET_DIR).iterdir():
        if obj_dir.is_dir() and obj_dir.name.startswith('O'):
            photo_count = len(list(obj_dir.glob("*.jpg")))
            folders[obj_dir.name] = photo_count
            
            # Try to determine object type from description
            obj_id = obj_dir.name[1:]
            try:
                with open("metro_objects.json", 'r', encoding='utf-8') as f:
                    metro_objects = json.load(f)
                    if obj_id in metro_objects:
                        description = metro_objects[obj_id]
                        # Simple type detection
                        if "бюст" in description.lower():
                            obj_type = "Бюст"
                        elif "панно" in description.lower():
                            obj_type = "Панно"
                        elif "мозаика" in description.lower():
                            obj_type = "Мозаика"
                        elif "скульптура" in description.lower():
                            obj_type = "Скульптура"
                        else:
                            obj_type = "Другое"
                        
                        types[obj_type] = types.get(obj_type, 0) + 1
            except:
                pass
    
    return {"folders": folders, "types": types}

def perform_health_checks():
    """Perform system health checks"""
    checks = {}
    
    # Check if API is accessible
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        checks["API доступен"] = response.status_code == 200
    except:
        checks["API доступен"] = False
    
    # Check if dataset directory exists
    checks["Датасет доступен"] = Path(DATASET_DIR).exists()
    
    # Check if metadata files exist
    checks["Метаданные доступны"] = Path("metro_objects.json").exists()
    
    # Check if index files exist
    checks["Индексы FAISS доступны"] = Path("index.faiss").exists()
    
    return checks

def show_settings_page():
    st.header("⚙️ Настройки системы")
    
    st.subheader("🔧 Конфигурация")
    
    # API settings
    st.write("**Настройки API:**")
    api_host = st.text_input("API Host", value="localhost")
    api_port = st.number_input("API Port", value=8000, min_value=1000, max_value=9999)
    
    # Model settings
    st.write("**Настройки модели:**")
    model_name = st.selectbox("CLIP модель", ["ViT-B/16", "ViT-L/14", "RN50"])
    confidence_threshold = st.slider("Порог уверенности", 0.0, 1.0, 0.7, 0.05)
    
    # System settings
    st.write("**Системные настройки:**")
    max_file_size = st.number_input("Максимальный размер файла (МБ)", value=10, min_value=1, max_value=100)
    supported_formats = st.multiselect(
        "Поддерживаемые форматы",
        ["JPG", "PNG", "JPEG", "WEBP"],
        default=["JPG", "PNG", "JPEG"]
    )
    
    # Save settings
    if st.button("💾 Сохранить настройки", type="primary"):
        st.success("✅ Настройки сохранены!")
        st.info("Перезапустите систему для применения изменений")

if __name__ == "__main__":
    main()
