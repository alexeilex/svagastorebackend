"""Debugger-friendly tests.

These tests are written so you can run them under a debugger (PyCharm/VSCode).
They perform synchronous setup/teardown and invoke async service methods via
asyncio.run so you can set breakpoints inside the service functions or models.

Usage:
  - Run with pytest and set breakpoints in the code under test, or
  - Run this file directly with the project's venv python: python -m pytest -q tests/debugger_tests.py

The tests will:
  - seed the test sqlite DB using src.app.db.test_data.setup_test_data
  - call a couple of AppService methods (get_apps_by_category, get_all_categories, get_top_apps)
  - print results so you can inspect them in the debugger
"""
from pathlib import Path
import asyncio
import os
import sys

# When running this file directly under a debugger (or as a script), pytest's
# conftest.py is not executed and the `src` package may not be on sys.path.
# Add project root to sys.path so `from src...` imports work when debugging.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.services.app_service import AppService
from src.app.db import test_data as td


DB_URL = os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{Path(__file__).resolve().parents[2] / 'data' / 'test_sqlite.db'}"


def setup():
    # Create tables and seed sample data synchronously
    print("[debugger_tests] setting up test data at:", DB_URL)
    info = td.setup_test_data(DB_URL)
    print("[debugger_tests] seeded:", info)
    return info


def teardown():
    print("[debugger_tests] tearing down test DB")
    td.teardown_test_data(DB_URL, drop_all=False)


def run_service_checks():
    svc = AppService()
    # Set breakpoints in these service calls to inspect internal SQLAlchemy objects
    # Example breakpoint location: inside AppService.get_apps_by_category
    payload = type("Q", (), {"category": "shooter", "quantity_apps": 10})
    apps = svc.get_apps_by_category(payload)
    print("[debugger_tests] apps for 'shooter':", apps)

    cats = svc.get_all_categories()
    print("[debugger_tests] categories:", cats)

    top = svc.get_top_apps(None)
    print("[debugger_tests] top apps:", top)

    # small sanity checks; assert to help tests fail explicitly under CI if something's wrong
    assert isinstance(apps, list)
    assert isinstance(cats, list)
    assert isinstance(top, list)



def test_debugger_flow():
    teardown()

    info = setup()
    try:
        run_service_checks()
    finally:
        teardown()

if __name__ == '__main__':
    test_debugger_flow()
