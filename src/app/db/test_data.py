"""Helpers for creating and removing synchronous test data.

This module is synchronous (not async) and intended to be used in unit tests
or local development scripts. It creates tables (if needed), inserts a few
sample users, categories and apps, and can tear down the test database.

By default it uses `data/test_sqlite.db` in the repository root. You can
pass a different SQLite URL or any SQLAlchemy URL to the functions.
"""
from pathlib import Path
import sys
from typing import Dict, Any, Optional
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
        cat_games = CategoryBase(ru_name="Shooter", slug="shooter")
        cat_tools = CategoryBase(ru_name="Tools", slug="tools")
        session.add_all([cat_games, cat_tools])
        session.flush()

        # Create sample users (developers)
        dev_alex = UserBase(name="Alex Dev", email="alex@example.com", password_hash="hash1", role="developer")
        dev_bob = UserBase(name="Bob Dev", email="bob@example.com", password_hash="hash2", role="developer")
        session.add_all([dev_alex, dev_bob])
        session.flush()

        # Create sample apps
        app1 = AppBase(
            developer_id=dev_alex.id,
            developer_company_name = "Oloong",
            title="Space Shooter",
            description="Exciting space shooter",
            category_id=cat_games.id,
            icon_url=str(Path("data/apps/icons/space_shooter_icon.apk")),
            price=0.0,
            version="1.2.0",
            apk_file_url=str(Path("data/apps/apks/space_shooter.apk")),
            size=24.5,
            download_count=42,
            age_rule = 16,
        )

        app2 = AppBase(
            developer_id=dev_bob.id,
            developer_company_name = "China Int",
            title="Tiny Tools",
            description="Handy utilities",
            category_id=cat_tools.id,
            icon_url=str(Path("data/apps/apks/icons/tiny_tools_icon.png")),
            price=1.99,
            version="0.9.1",
            apk_file_url=str(Path("data/apps/apks/tiny_tools.apk")),
            size=3.1,
            download_count=7,
            age_rule = 16,
        )

        app3 = AppBase(
            developer_id=dev_alex.id,
            developer_company_name = "BigBoss",
            title="Camera Pro",
            description="Just a camera pro",
            category_id=cat_games.id,
            icon_url=str(Path("data/apps/apks/icons/camera_pro_icon.png")),
            price=0.0,
            version="1.2.0",
            apk_file_url=str(Path("data/apps/apks/camera_pro.apk")),
            size=55.5,
            download_count=12,
            age_rule = 18,
        )


        session.add_all([app1, app2, app3])
        session.commit()

        return {
            "categories": {"games_id": cat_games.id, "tools_id": cat_tools.id},
            "users": {"alex_id": dev_alex.id, "bob_id": dev_bob.id},
            "apps": {"space_id": app1.id, "tools_id": app2.id},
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
    print("Setting up test data...")
    teardown_test_data()
    info = setup_test_data()
    print("Inserted:", info)
    # For convenience: uncomment next line to teardown immediately
    # teardown_test_data()
