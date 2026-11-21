import sys
from pathlib import Path
from unittest.mock import MagicMock
import pytest

# Ensure repository root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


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
