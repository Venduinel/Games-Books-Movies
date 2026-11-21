import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import MagicMock
import pytest

# Ensure repository root is on sys.path before importing application modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402


@pytest.fixture
def mock_storage():
    """Mock storage module for unit testing services."""
    storage_mock = MagicMock()
    storage_mock.load_media_items.return_value = []
    storage_mock.save_media_items.return_value = None
    return storage_mock


@pytest.fixture
def sample_media_records():
    """Sample raw records representing media items in storage."""
    return [
        {
            "id": 1,
            "title": "The Matrix",
            "type": "MOVIE",
            "ratings": [9, 8],
            "rated_by": ["user_1", "user_2"],
        },
        {
            "id": 2,
            "title": "The Witcher 3",
            "type": "GAME",
            "ratings": [10],
            "rated_by": ["user_1"],
        },
        {
            "id": 3,
            "title": "Dune",
            "type": "BOOK",
            "ratings": [],
            "rated_by": [],
        },
    ]


@pytest.fixture
def app():
    """Create Flask application configured with an isolated temporary JSON file."""
    temp_file = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    temp_path = temp_file.name
    temp_file.close()

    application = create_app({"TESTING": True, "DATA_FILE": temp_path})

    yield application

    if os.path.exists(temp_path):
        os.remove(temp_path)


@pytest.fixture
def client(app):
    """Test client for making HTTP requests."""
    return app.test_client()
