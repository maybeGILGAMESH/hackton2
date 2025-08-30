import streamlit as st
import requests
import json
from PIL import Image
import io
import base64

# Configuration
API_BASE_URL = "http://localhost:8000"

def main():
    st.set_page_config(
        page_title="Metro Objects Recognition",
        page_icon="🚇",
        layout="wide"
    )
    
    st.title("🚇 Распознавание объектов московского метро")
    st.markdown("Загрузите фотографию культурного объекта из московского метро для получения информации о нем")
    
    # Sidebar navigation
    st.sidebar.title("Навигация")
    page = st.sidebar.selectbox(
        "Выберите страницу",
        ["Распознавание", "Каталог объектов", "Статистика"]
    )
    
    if page == "Распознавание":
        show_recognition_page()
    elif page == "Каталог объектов":
        show_catalog_page()
    elif page == "Статистика":
        show_stats_page()

def show_recognition_page():
    st.header("🔍 Распознавание объекта")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Выберите изображение",
        type=['png', 'jpg', 'jpeg'],
        help="Поддерживаются форматы PNG, JPG, JPEG"
    )
    
    if uploaded_file is not None:
        # Display uploaded image
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Загруженное изображение")
            image = Image.open(uploaded_file)
            st.image(image, caption="Загруженное изображение", use_column_width=True)
        
        with col2:
            st.subheader("Результат распознавания")
            
            if st.button("🔍 Распознать объект", type="primary"):
                with st.spinner("Обрабатываю изображение..."):
                    try:
                        # Prepare file for API
                        files = {"file": uploaded_file.getvalue()}
                        
                        # Make API request
                        response = requests.post(
                            f"{API_BASE_URL}/api/recognize",
                            files=files
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            
                            if result["success"]:
                                st.success(f"✅ Объект распознан!")
                                
                                # Display results
                                st.metric("ID объекта", result["object_id"])
                                st.metric("Уверенность", f"{result['confidence']:.2%}")
                                
                                st.subheader("Описание объекта")
                                st.markdown(result["description"])
                                
                            else:
                                st.warning("⚠️ Объект не распознан")
                                st.info(result["message"])
                        else:
                            st.error(f"❌ Ошибка API: {response.status_code}")
                            st.text(response.text)
                            
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Не удается подключиться к API серверу")
                        st.info("Убедитесь, что backend сервер запущен на http://localhost:8000")
                    except Exception as e:
                        st.error(f"❌ Ошибка: {str(e)}")

def show_catalog_page():
    st.header("📚 Каталог объектов")
    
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
            
            # Display objects
            for obj in filtered_objects:
                with st.expander(f"Объект #{obj['id']}"):
                    st.markdown(obj["description"])
                    
        else:
            st.error(f"Ошибка загрузки каталога: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Не удается подключиться к API серверу")
        st.info("Убедитесь, что backend сервер запущен на http://localhost:8000")

def show_stats_page():
    st.header("📊 Статистика системы")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats")
        if response.status_code == 200:
            stats = response.json()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Всего объектов", stats["total_objects"])
            
            with col2:
                st.metric("Версия API", stats["api_version"])
            
            with col3:
                st.metric("Устройство", stats["device"])
                
            # Additional info
            st.subheader("Информация о системе")
            st.info("""
            Система распознавания объектов московского метро использует:
            - CLIP модель для извлечения признаков изображений
            - FAISS для быстрого поиска похожих объектов
            - FastAPI backend для обработки запросов
            - Streamlit для пользовательского интерфейса
            """)
            
        else:
            st.error(f"Ошибка загрузки статистики: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Не удается подключиться к API серверу")
        st.info("Убедитесь, что backend сервер запущен на http://localhost:8000")

if __name__ == "__main__":
    main()
