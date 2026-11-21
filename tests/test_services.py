import pytest
from app.services import (
    DuplicateRatingError,
    InvalidRatingError,
    MediaService,
    calculate_average,
)


def test_valid_rating_in_range_succeeds(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [
        {"id": 1, "title": "Inception", "type": "MOVIE", "ratings": [], "rated_by": []}
    ]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    updated_item = service.add_rating(media_id=1, score=8, user_id="default_user")

    # Assert
    assert 8 in updated_item.ratings
    assert "default_user" in updated_item.rated_by
    mock_storage.save_media_items.assert_called_once()


def test_rating_0_raises():
    # Arrange
    service = MediaService(data_file="dummy.json")

    # Act & Assert
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=0)
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)


def test_rating_11_raises():
    # Arrange
    service = MediaService(data_file="dummy.json")

    # Act & Assert
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=11)
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)


def test_rating_none_raises():
    # Arrange
    service = MediaService(data_file="dummy.json")

    # Act & Assert
    with pytest.raises(InvalidRatingError) as exc_info:
        service.add_rating(media_id=1, score=None)
    assert "Score must be an integer between 1 and 10" in str(exc_info.value)


def test_duplicate_rating_raises(mock_storage):
    # Arrange
    mock_storage.load_media_items.return_value = [
        {
            "id": 1,
            "title": "Inception",
            "type": "MOVIE",
            "ratings": [9],
            "rated_by": ["default_user"],
        }
    ]
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act & Assert
    with pytest.raises(DuplicateRatingError) as exc_info:
        service.add_rating(media_id=1, score=8, user_id="default_user")
    assert "User 'default_user' has already rated" in str(exc_info.value)


def test_average_of_multiple_ratings_is_correct():
    # Arrange
    ratings = [7, 8, 9]

    # Act
    avg = calculate_average(ratings)

    # Assert
    assert avg == 8.0


def test_average_of_empty_list_returns_none():
    # Arrange
    ratings = []

    # Act
    avg = calculate_average(ratings)

    # Assert
    assert avg is None


def test_average_of_single_rating_returns_that_value():
    # Arrange
    ratings = [7]

    # Act
    avg = calculate_average(ratings)

    # Assert
    assert avg == 7.0


def test_filter_movie_returns_only_movies(mock_storage, sample_media_records):
    # Arrange
    mock_storage.load_media_items.return_value = sample_media_records
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    movies = service.get_all(media_type="MOVIE")

    # Assert
    assert len(movies) == 1
    assert movies[0].type == "MOVIE"
    assert movies[0].title == "The Matrix"


def test_filter_game_returns_only_games(mock_storage, sample_media_records):
    # Arrange
    mock_storage.load_media_items.return_value = sample_media_records
    service = MediaService(data_file="dummy.json", storage_module=mock_storage)

    # Act
    games = service.get_all(media_type="GAME")

    # Assert
    assert len(games) == 1
    assert games[0].type == "GAME"
    assert games[0].title == "The Witcher 3"
