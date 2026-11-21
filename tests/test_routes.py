def test_post_media_valid_returns_201(client):
    # Arrange
    payload = {"title": "Inception", "type": "MOVIE"}

    # Act
    response = client.post("/api/media", json=payload)
    data = response.get_json()

    # Assert
    assert response.status_code == 201
    assert data["id"] == 1
    assert data["title"] == "Inception"
    assert data["type"] == "MOVIE"
    assert data["ratings"] == []


def test_post_media_missing_title_returns_400(client):
    # Arrange
    payload = {"title": "", "type": "MOVIE"}

    # Act
    response = client.post("/api/media", json=payload)
    data = response.get_json()

    # Assert
    assert response.status_code == 400
    assert "error" in data


def test_post_media_invalid_type_returns_400(client):
    # Arrange
    payload = {"title": "Inception", "type": "INVALID_TYPE"}

    # Act
    response = client.post("/api/media", json=payload)
    data = response.get_json()

    # Assert
    assert response.status_code == 400
    assert "error" in data


def test_get_media_empty_returns_200_and_empty_list(client):
    # Arrange: empty database in temporary JSON file

    # Act
    response = client.get("/api/media")
    data = response.get_json()

    # Assert
    assert response.status_code == 200
    assert data == []


def test_get_media_after_adding_one_returns_200_with_item(client):
    # Arrange
    client.post("/api/media", json={"title": "The Matrix", "type": "MOVIE"})

    # Act
    response = client.get("/api/media")
    data = response.get_json()

    # Assert
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["title"] == "The Matrix"
    assert data[0]["type"] == "MOVIE"


def test_get_media_filter_by_type_filters_correctly(client):
    # Arrange
    client.post("/api/media", json={"title": "The Matrix", "type": "MOVIE"})
    client.post("/api/media", json={"title": "Witcher 3", "type": "GAME"})
    client.post("/api/media", json={"title": "Solaris", "type": "BOOK"})

    # Act
    response = client.get("/api/media?type=MOVIE")
    data = response.get_json()

    # Assert
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["title"] == "The Matrix"
    assert data[0]["type"] == "MOVIE"


def test_post_media_ratings_valid_returns_201(client):
    # Arrange
    create_res = client.post("/api/media", json={"title": "Dune", "type": "BOOK"})
    media_id = create_res.get_json()["id"]

    # Act
    response = client.post(f"/api/media/{media_id}/ratings", json={"score": 9})
    data = response.get_json()

    # Assert
    assert response.status_code == 201
    assert data["ratings"] == [9]


def test_post_media_ratings_score_out_of_range_returns_400(client):
    # Arrange
    create_res = client.post("/api/media", json={"title": "Dune", "type": "BOOK"})
    media_id = create_res.get_json()["id"]

    # Act
    response = client.post(f"/api/media/{media_id}/ratings", json={"score": 15})
    data = response.get_json()

    # Assert
    assert response.status_code == 400
    assert "error" in data


def test_post_media_ratings_duplicate_returns_409(client):
    # Arrange
    create_res = client.post("/api/media", json={"title": "Dune", "type": "BOOK"})
    media_id = create_res.get_json()["id"]
    client.post(f"/api/media/{media_id}/ratings", json={"score": 8})

    # Act
    duplicate_response = client.post(f"/api/media/{media_id}/ratings", json={"score": 10})
    data = duplicate_response.get_json()

    # Assert
    assert duplicate_response.status_code == 409
    assert "error" in data


def test_get_media_average_for_missing_id_returns_404(client):
    # Arrange
    non_existing_id = 9999

    # Act
    response = client.get(f"/api/media/{non_existing_id}/average")
    data = response.get_json()

    # Assert
    assert response.status_code == 404
    assert "error" in data
