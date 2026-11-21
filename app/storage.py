import json
import os
import tempfile
from typing import Any


def load_media_items(file_path: str) -> list[dict[str, Any]]:
    """Load media items from a JSON file. Return empty list if file doesn't exist."""
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read().strip()
            if not content:
                return []
            return json.loads(content)
    except (json.JSONDecodeError, OSError):
        return []


def save_media_items(file_path: str, items: list[dict[str, Any]]) -> None:
    """Save media items to a JSON file atomically using a temporary file."""
    dir_name = os.path.dirname(os.path.abspath(file_path))
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)

    temp_file = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=dir_name,
        delete=False,
    )
    temp_path = temp_file.name
    try:
        json.dump(items, temp_file, indent=2)
        temp_file.flush()
        os.fsync(temp_file.fileno())
        temp_file.close()
        os.replace(temp_path, file_path)
    except Exception:
        temp_file.close()
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise
