from dataclasses import dataclass, field
from typing import Any
from flask import current_app
from app import storage

DEFAULT_USER_ID = "default_user"
VALID_MEDIA_TYPES = {"MOVIE", "GAME", "BOOK"}


class MediaRatingError(Exception):
    """Base exception for domain errors."""


class InvalidRatingError(MediaRatingError):
    """Raised when rating score is outside [1, 10] or not an integer."""


class DuplicateRatingError(MediaRatingError):
    """Raised when a user rates the same media item more than once."""


class MediaNotFoundError(MediaRatingError):
    """Raised when a media item cannot be found."""


class InvalidMediaDataError(MediaRatingError):
    """Raised when media creation payload is invalid."""


def calculate_average(ratings: list[int]) -> float | None:
    """Calculate the arithmetic mean of ratings. Return None if empty."""
    if not ratings:
        return None
    return round(sum(ratings) / len(ratings), 2)


@dataclass
class MediaItem:
    id: int
    title: str
    type: str
    ratings: list[int] = field(default_factory=list)
    rated_by: list[str] = field(default_factory=list)

    @property
    def average_rating(self) -> float | None:
        return calculate_average(self.ratings)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "type": self.type,
            "ratings": list(self.ratings),
        }

    def to_storage_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "type": self.type,
            "ratings": list(self.ratings),
            "rated_by": list(self.rated_by),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MediaItem":
        return cls(
            id=data["id"],
            title=data["title"],
            type=data["type"],
            ratings=list(data.get("ratings", [])),
            rated_by=list(data.get("rated_by", [])),
        )


class MediaService:
    def __init__(self, data_file: str = "data.json", storage_module=storage):
        self.data_file = data_file
        self.storage = storage_module

    def get_all(self, media_type: str | None = None) -> list[MediaItem]:
        raw_items = self.storage.load_media_items(self.data_file)
        items = [MediaItem.from_dict(item) for item in raw_items]
        if media_type:
            target_type = media_type.strip().upper()
            items = [item for item in items if item.type.upper() == target_type]
        return items

    def get_by_id(self, media_id: int) -> MediaItem:
        items = self.get_all()
        for item in items:
            if item.id == media_id:
                return item
        raise MediaNotFoundError(f"Media item with id {media_id} was not found.")

    def create(self, title: Any, media_type: Any) -> MediaItem:
        if not title or not isinstance(title, str) or not title.strip():
            raise InvalidMediaDataError("Title must be a non-empty string.")

        if not media_type or not isinstance(media_type, str):
            raise InvalidMediaDataError("Media type must be provided as a string.")

        normalized_type = media_type.strip().upper()
        if normalized_type not in VALID_MEDIA_TYPES:
            valid_list = ", ".join(sorted(VALID_MEDIA_TYPES))
            raise InvalidMediaDataError(
                f"Invalid media type '{media_type}'. Allowed types: {valid_list}."
            )

        raw_items = self.storage.load_media_items(self.data_file)
        existing_ids = [item.get("id", 0) for item in raw_items]
        new_id = max(existing_ids, default=0) + 1

        new_item = MediaItem(
            id=new_id,
            title=title.strip(),
            type=normalized_type,
            ratings=[],
            rated_by=[],
        )
        raw_items.append(new_item.to_storage_dict())
        self.storage.save_media_items(self.data_file, raw_items)
        return new_item

    def add_rating(
        self, media_id: int, score: Any, user_id: str = DEFAULT_USER_ID
    ) -> MediaItem:
        if score is None or type(score) is not int or score < 1 or score > 10:
            raise InvalidRatingError(
                f"Score must be an integer between 1 and 10, got {score}."
            )

        raw_items = self.storage.load_media_items(self.data_file)
        target_item: MediaItem | None = None
        target_index: int = -1

        for idx, raw in enumerate(raw_items):
            if raw.get("id") == media_id:
                target_item = MediaItem.from_dict(raw)
                target_index = idx
                break

        if target_item is None or target_index == -1:
            raise MediaNotFoundError(f"Media item with id {media_id} was not found.")

        if user_id in target_item.rated_by:
            raise DuplicateRatingError(
                f"User '{user_id}' has already rated media item {media_id}."
            )

        target_item.ratings.append(score)
        target_item.rated_by.append(user_id)
        raw_items[target_index] = target_item.to_storage_dict()
        self.storage.save_media_items(self.data_file, raw_items)
        return target_item

    def get_average(self, media_id: int) -> float | None:
        item = self.get_by_id(media_id)
        return calculate_average(item.ratings)


def get_media_service() -> MediaService:
    data_file = current_app.config.get("DATA_FILE", "data.json")
    return MediaService(data_file=data_file)
