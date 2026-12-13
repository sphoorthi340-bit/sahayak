# backend/tests/conftest.py
# Runs before any test module is collected.
# Disable hardware input and create a fresh database for each test.

import os
import pytest

os.environ["SERIAL_PORT"] = ""

import main


@pytest.fixture(autouse=True)
def test_database(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "test.sqlite")
    monkeypatch.setattr(main, "_demo_task", None)
    main.init_db()
