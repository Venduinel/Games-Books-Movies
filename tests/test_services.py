import pytest
from app.services import (
    DuplicateRatingError,
    InvalidMediaDataError,
    InvalidRatingError,
    MediaItem,
    MediaNotFoundError,
    MediaService,
    calculate_average,
)


def test_create_media_trims_title_normalizes_type_and_assigns_id(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [{"id": 2, "title": "Dune", "type": "BOOK", "ratings": [], "rated_by": []}]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    created = service.create(title="  The Matrix  ", media_type="movie")

    # Assert
    assert created.id == 3
    assert created.title == "The Matrix"
    assert created.type == "MOVIE"
    mock_storage.save_media_items.assert_called_once()


def test_create_media_with_blank_title_raises_error(mock_storage):
    # Arrange
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(InvalidMediaDataError) as exc_info:
        service.create(title="   ", media_type="MOVIE")

    # Assert
    assert "Title must be a non-empty string" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_create_media_with_unsupported_type_raises_error(mock_storage):
    # Arrange
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(InvalidMediaDataError) as exc_info:
        service.create(title="Inception", media_type="PODCAST")

    # Assert
    assert "Invalid media type" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_media_item_to_dict_hides_internal_rated_by_list():
    # Arrange
    item = MediaItem(id=1, title="Dune", type="BOOK", ratings=[9], rated_by=["alice"])

    # Act
    public_dict = item.to_dict()
    storage_dict = item.to_storage_dict()

    # Assert
    assert "rated_by" not in public_dict
    assert storage_dict["rated_by"] == ["alice"]


def test_get_all_filters_by_type_case_insensitively(mock_storage, sample_media_records):
    # Arrange
    mock_storage.load_media_items.return_value = sample_media_records
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    games = service.get_all(media_type="  game  ")

    # Assert
    assert len(games) == 1
    assert games[0].type == "GAME"
    assert games[0].title == "The Witcher 3"


def test_get_by_id_missing_media_raises_not_found(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = []
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(MediaNotFoundError) as exc_info:
        service.get_by_id(media_id=42)

    # Assert
    assert "42" in str(exc_info.value)


def test_add_rating_valid_score_persists_rating_and_user(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [{"id": 1, "title": "Inception", "type": "MOVIE", "ratings": [], "rated_by": []}]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    updated_item = service.add_rating(media_id=1, score=8, user_id="default_user")

    # Assert
    assert updated_item.ratings == [8]
    assert updated_item.rated_by == ["default_user"]
    mock_storage.save_media_items.assert_called_once()


def test_add_rating_below_minimum_raises_error(mock_storage):
    # Arrange
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=0)

    # Assert
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_add_rating_above_maximum_raises_error(mock_storage):
    # Arrange
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=11)

    # Assert
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_add_rating_rejects_boolean_score(mock_storage):
    # Arrange
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=True)

    # Assert
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_add_rating_blocks_duplicate_from_same_user(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [{"id": 1, "title": "Inception", "type": "MOVIE", "ratings": [9], "rated_by": ["default_user"]}]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    with pytest.raises(DuplicateRatingError) as exc_info:
        service.add_rating(media_id=1, score=8, user_id="default_user")

    # Assert
    assert "User 'default_user' has already rated" in str(exc_info.value)
    mock_storage.save_media_items.assert_not_called()


def test_add_rating_allows_multiple_distinct_users(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [{"id": 1, "title": "Inception", "type": "MOVIE", "ratings": [8], "rated_by": ["default_user"]}]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    updated_item = service.add_rating(media_id=1, score=10, user_id="alice")

    # Assert
    assert updated_item.ratings == [8, 10]
    assert updated_item.rated_by == ["default_user", "alice"]
    mock_storage.save_media_items.assert_called_once()


def test_calculate_average_of_empty_list_returns_none():
    # Arrange
    ratings = []

    # Act
    avg = calculate_average(ratings)

    # Assert
    assert avg is None


def test_calculate_average_computes_and_rounds_mean():
    # Arrange
    ratings = [7, 8, 10]

    # Act
    avg = calculate_average(ratings)

    # Assert
    assert avg == 8.33
