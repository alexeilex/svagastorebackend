from pathlib import Path
import sys
from typing import Dict, Any, Optional, List
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker



# Ensure project root is on sys.path so `from src...` imports work when running
# this file directly (e.g. `python src/app/db/test_data.py`).
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.db.models import Base, UserBase, CategoryBase, AppBase
from src.app.db.database import SessionLocal, engine


def setup_test_data() -> Dict[str, Any]:
    """Create tables and insert sample data.

    Returns a dict with created objects' ids for convenience.
    """

    # Create tables if not exist
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        # Create sample categories
        categories = [
            CategoryBase(ru_name="Шутеры", slug="shooter"),
            CategoryBase(ru_name="Инструменты", slug="tools"),
            CategoryBase(ru_name="Социальные", slug="social"),
            CategoryBase(ru_name="Образование", slug="education"),
            CategoryBase(ru_name="Музыка", slug="music"),
            CategoryBase(ru_name="Фотография", slug="photography"),
            CategoryBase(ru_name="Здоровье", slug="health"),
            CategoryBase(ru_name="Финансы", slug="finance"),
        ]
        session.add_all(categories)
        session.flush()

        # Create sample users (developers)
        developers = [
            UserBase(name="Алексей Разработчик", email="alex@example.com", password_hash="hash1", role="developer"),
            UserBase(name="Боб Программист", email="bob@example.com", password_hash="hash2", role="developer"),
            UserBase(name="Каролина Создатель", email="carol@example.com", password_hash="hash3", role="developer"),
            UserBase(name="Дмитрий Девелопер", email="dmitry@example.com", password_hash="hash4", role="developer"),
        ]
        session.add_all(developers)
        session.flush()

        # Create 15 sample apps
        apps = [
            # Игры (шутеры)
            AppBase(
                developer_id=developers[0].id,
                developer_company_name = "Alibaba",
                title="Космический Шутер",
                description="Захватывающий шутер в космическом пространстве с потрясающей графикой",
                category_id=categories[0].id,
                icon_url="/data/apps/icons/space_shooter_icon.png",
                price=0.0,
                version="1.2.0",
                apk_file_url=str(Path("data/apps/apks/space_shooter.apk")),
                size=245.5,
                download_count=42150,
                age_rule=12,
            ),
            AppBase(
                developer_id=developers[1].id,
                developer_company_name = "Alibaba",
                title="Зомби Апокалипсис",
                description="Выживание в мире, захваченном зомби. Собирайте ресурсы, стройте укрытия",
                category_id=categories[0].id,
                icon_url="/data/apps/icons/zombie_apocalypse_icon.png",
                price=4.99,
                version="2.1.3",
                apk_file_url=str(Path("data/apps/apks/zombie_apocalypse.apk")),
                size=890.2,
                download_count=187500,
                age_rule=16,
            ),
            
            # Инструменты
            AppBase(
                developer_id=developers[1].id,
                developer_company_name = "BigBoss",
                title="Умные Инструменты",
                description="Набор полезных утилит для повседневного использования",
                category_id=categories[1].id,
                icon_url="/data/apps/icons/smart_tools_icon.png",
                price=1.99,
                version="0.9.1",
                apk_file_url=str(Path("data/apps/apks/smart_tools.apk")),
                size=31.5,
                download_count=7500,
                age_rule=6,
            ),
            AppBase(
                developer_id=developers[2].id,
                developer_company_name = "Gnome",
                title="Файловый Менеджер Pro",
                description="Мощный менеджер файлов с облачной синхронизацией",
                category_id=categories[1].id,
                icon_url="/data/apps/icons/file_manager_icon.png",
                price=0.0,
                version="3.5.2",
                apk_file_url=str(Path("data/apps/apks/file_manager.apk")),
                size=15.8,
                download_count=452000,
            ),
            
            # Социальные сети
            AppBase(
                developer_id=developers[3].id,
                developer_company_name = "Ilm",
                title="Социальная Сеть Connect",
                description="Общайтесь с друзьями и находите новых по всему миру",
                category_id=categories[2].id,
                icon_url="/data/apps/icons/social_connect_icon.png",
                price=0.0,
                version="5.12.1",
                apk_file_url=str(Path("data/apps/apks/social_connect.apk")),
                size=78.3,
                download_count=1250000,
                age_rule=16,
            ),
            AppBase(
                developer_id=developers[0].id,
                developer_company_name = "MAX",
                title="Видео Чат Live",
                description="Высококачественные видеозвонки с эффектами и фильтрами",
                category_id=categories[2].id,
                icon_url="/data/apps/icons/video_chat_icon.png",
                price=0.0,
                version="2.7.4",
                apk_file_url=str(Path("data/apps/apks/video_chat.apk")),
                size=42.1,
                download_count=890000,
                age_rule=12,
            ),
            
            # Образование
            AppBase(
                developer_id=developers[2].id,
                developer_company_name = "MAXMAX",
                title="Изучение Языков",
                description="Интерактивное изучение иностранных языков с игровыми элементами",
                category_id=categories[3].id,
                icon_url="/data/apps/icons/language_learning_icon.png",
                price=0.0,
                version="4.3.0",
                apk_file_url=str(Path("data/apps/apks/language_learning.apk")),
                size=156.7,
                download_count=345000,
                age_rule=8,
            ),
            AppBase(
                developer_id=developers[3].id,
                developer_company_name = "MatChi",
                title="Математика для Детей",
                description="Веселые математические игры для детей от 5 до 12 лет",
                category_id=categories[3].id,
                icon_url="/data/apps/icons/math_for_kids_icon.png",
                price=2.99,
                version="1.8.2",
                apk_file_url=str(Path("data/apps/apks/math_for_kids.apk")),
                size=87.4,
                download_count=123000,
                age_rule=6,
            ),
            
            # Музыка
            AppBase(
                developer_id=developers[0].id,
                developer_company_name = "Kitaiosa",
                title="Музыкальный Плеер",
                description="Продвинутый музыкальный плеер с эквалайзером и текстами песен",
                category_id=categories[4].id,
                icon_url="/data/apps/icons/music_player_icon.png",
                price=0.0,
                version="7.2.1",
                apk_file_url=str(Path("data/apps/apks/music_player.apk")),
                size=23.9,
                download_count=567000,
            ),
            AppBase(
                developer_id=developers[1].id,
                developer_company_name = "Sfaeg",
                title="Битмейкер Studio",
                description="Создавайте профессиональные биты на своем устройстве",
                category_id=categories[4].id,
                icon_url="/data/apps/icons/beatmaker_icon.png",
                price=9.99,
                version="3.1.5",
                apk_file_url=str(Path("data/apps/apks/beatmaker.apk")),
                size=345.8,
                download_count=45000,
            ),
            
            # Фотография
            AppBase(
                developer_id=developers[2].id,
                developer_company_name = "Pixel",
                title="Photo Editor",
                description="Мощный редактор фотографий с AI-фильтрами и эффектами",
                category_id=categories[5].id,
                icon_url="/data/apps/icons/photo_editor_icon.png",
                price=0.0,
                version="6.4.3",
                apk_file_url=str(Path("data/apps/apks/photo_editor.apk")),
                size=134.2,
                download_count=678000,
            ),
            AppBase(
                developer_id=developers[3].id,
                developer_company_name = "Pixel",
                title="Камера 4K Pro",
                description="Профессиональная съемка с ручными настройками и стабилизацией",
                category_id=categories[5].id,
                icon_url="/data/apps/icons/camera_pro_icon.png",
                price=3.99,
                version="2.9.7",
                apk_file_url=str(Path("data/apps/apks/camera_pro.apk")),
                size=89.6,
                download_count=234000,
            ),
            
            # Здоровье
            AppBase(
                developer_id=developers[0].id,
                developer_company_name = "Fitness",
                title="Фитнес Трекер",
                description="Отслеживайте тренировки, питание и прогресс",
                category_id=categories[6].id,
                icon_url="/data/apps/icons/fitness_tracker_icon.png",
                price=0.0,
                version="3.8.1",
                apk_file_url=str(Path("data/apps/apks/fitness_tracker.apk")),
                size=45.3,
                download_count=389000,
            ),
            AppBase(
                developer_id=developers[1].id,
                developer_company_name = "Fitness",
                title="Медитация и Сон",
                description="Гидные медитации и звуки для улучшения сна",
                category_id=categories[6].id,
                icon_url="/data/apps/icons/meditation_icon.png",
                price=0.0,
                version="1.5.2",
                apk_file_url=str(Path("data/apps/apks/meditation.apk")),
                size=67.8,
                download_count=156000,
            ),
            
            # Финансы
            AppBase(
                developer_id=developers[2].id,
                developer_company_name = "MoneYou",
                title="Бюджет и Финансы",
                description="Управление личными финансами и планирование бюджета",
                category_id=categories[7].id,
                icon_url="/data/apps/icons/budget_app_icon.png",
                price=0.0,
                version="4.2.0",
                apk_file_url=str(Path("data/apps/apks/budget_app.apk")),
                size=28.4,
                download_count=278000,
            )
        ]

        session.add_all(apps)
        session.flush()

        # Create mapping for easy access in tests
        category_map = {cat.slug: cat.id for cat in categories}
        developer_map = {dev.email: dev.id for dev in developers}
        app_map = {app.title: app.id for app in apps}

        session.commit()

        return {
            "categories": category_map,
            "users": developer_map,
            "apps": app_map,
            "objects": {
                "categories": categories,
                "developers": developers,
                "apps": apps
            }
        }
    finally:
        session.close()


def teardown_test_data(drop_all: bool = True) -> None:
    """Remove test data. By default drops all tables (useful for full cleanup).

    If `drop_all` is False it will only delete rows from the main tables.
    """
    session = SessionLocal()
    try:
        if drop_all:
            Base.metadata.drop_all(bind=engine)
        else:
            # delete rows but keep schema
            session.query(AppBase).delete()
            session.query(CategoryBase).delete()
            session.query(UserBase).delete()
            session.commit()
    finally:
        session.close()


if __name__ == "__main__":
    # If run directly, set up test data
    print("Setting up test data...")
    teardown_test_data()
    result = setup_test_data()
    print(f"Created {len(result['objects']['categories'])} categories")
    print(f"Created {len(result['objects']['developers'])} developers")
    print(f"Created {len(result['objects']['apps'])} apps")
    print("Test data setup completed!")