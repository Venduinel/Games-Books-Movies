import json


def test_api_create_and_get_media_persists_record_to_json_file(client, app):
    # Arrange
    payload = {"title": "Inception", "type": "MOVIE"}

    # Act
    create_res = client.post("/api/media", json=payload)
    media_id = create_res.get_json()["id"]
    get_res = client.get(f"/api/media/{media_id}")
    with open(app.config["DATA_FILE"], "r", encoding="utf-8") as file:
        disk_records = json.load(file)

    # Assert
    assert create_res.status_code == 201
    assert get_res.status_code == 200
    assert disk_records[0]["title"] == "Inception"


def test_api_create_media_missing_title_returns_400_and_leaves_storage_empty(client):
    # Arrange
    payload = {"title": "   ", "type": "MOVIE"}

    # Act
    response = client.post("/api/media", json=payload)
    list_res = client.get("/api/media")

    # Assert
    assert response.status_code == 400
    assert list_res.get_json() == []


def test_api_create_media_invalid_type_returns_400_and_leaves_storage_empty(client):
    # Arrange
    payload = {"title": "Inception", "type": "PODCAST"}

    # Act
    response = client.post("/api/media", json=payload)
    list_res = client.get("/api/media")

    # Assert
    assert response.status_code == 400
    assert list_res.get_json() == []


def test_api_list_media_returns_empty_array_on_fresh_storage(client):
    # Arrange
    endpoint = "/api/media"

    # Act
    response = client.get(endpoint)

    # Assert
    assert response.status_code == 200
    assert response.get_json() == []


def test_api_list_media_filters_items_by_type_query_param(client):
    # Arrange
    client.post("/api/media", json={"title": "The Matrix", "type": "MOVIE"})
    client.post("/api/media", json={"title": "Witcher 3", "type": "GAME"})
    client.post("/api/media", json={"title": "Solaris", "type": "BOOK"})

    # Act
    response = client.get("/api/media?type=MOVIE")
    data = response.get_json()

    # Assert
    assert response.status_code == 200
    assert [item["title"] for item in data] == ["The Matrix"]


def test_api_add_rating_persists_score_and_hides_rated_by_in_response(client, app):
    # Arrange
    media_id = client.post("/api/media", json={"title": "Dune", "type": "BOOK"}).get_json()["id"]

    # Act
    response = client.post(f"/api/media/{media_id}/ratings", json={"score": 9})
    with open(app.config["DATA_FILE"], "r", encoding="utf-8") as file:
        disk_records = json.load(file)

    # Assert
    assert response.status_code == 201
    assert "rated_by" not in response.get_json()
    assert disk_records[0]["rated_by"] == ["default_user"]


def test_api_add_rating_out_of_range_returns_400_without_altering_ratings(client):
    # Arrange
    media_id = client.post("/api/media", json={"title": "Dune", "type": "BOOK"}).get_json()["id"]

    # Act
    response = client.post(f"/api/media/{media_id}/ratings", json={"score": 15})
    stored_item = client.get(f"/api/media/{media_id}").get_json()

    # Assert
    assert response.status_code == 400
    assert stored_item["ratings"] == []


def test_api_duplicate_rating_returns_409_and_keeps_original_score(client):
    # Arrange
    media_id = client.post("/api/media", json={"title": "Dune", "type": "BOOK"}).get_json()["id"]
    client.post(f"/api/media/{media_id}/ratings", json={"score": 8})

    # Act
    duplicate_res = client.post(f"/api/media/{media_id}/ratings", json={"score": 10})
    stored_item = client.get(f"/api/media/{media_id}").get_json()

    # Assert
    assert duplicate_res.status_code == 409
    assert stored_item["ratings"] == [8]


def test_api_average_endpoint_computes_mean_across_multiple_users(client):
    # Arrange
    media_id = client.post("/api/media", json={"title": "Gladiator", "type": "MOVIE"}).get_json()["id"]
    client.post(f"/api/media/{media_id}/ratings", json={"score": 8, "user_id": "default_user"})
    client.post(f"/api/media/{media_id}/ratings", json={"score": 10, "user_id": "alice"})

    # Act
    response = client.get(f"/api/media/{media_id}/average")

    # Assert
    assert response.status_code == 200
    assert response.get_json()["average"] == 9.0


def test_api_request_for_nonexistent_media_returns_404_error(client):
    # Arrange
    missing_id = 9999

    # Act
    response = client.get(f"/api/media/{missing_id}")

    # Assert
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_ui_add_media_form_creates_item_accessible_via_rest_api(client):
    # Arrange
    form_data = {"title": "Hades", "type": "GAME"}

    # Act
    ui_res = client.post("/media/add", data=form_data, follow_redirects=True)
    api_res = client.get("/api/media")

    # Assert
    assert ui_res.status_code == 200
    assert api_res.get_json()[0]["title"] == "Hades"


def test_api_created_and_rated_media_renders_on_ui_homepage(client):
    # Arrange
    media_id = client.post("/api/media", json={"title": "Arrival", "type": "MOVIE"}).get_json()["id"]
    client.post(f"/api/media/{media_id}/ratings", json={"score": 9})

    # Act
    response = client.get("/")
    html = response.get_data(as_text=True)

    # Assert
    assert response.status_code == 200
    assert "Arrival" in html
    assert "9.0" in html


def test_ui_category_filter_renders_only_selected_media_type(client):
    # Arrange
    client.post("/api/media", json={"title": "Arrival", "type": "MOVIE"})
    client.post("/api/media", json={"title": "Doom", "type": "GAME"})

    # Act
    html = client.get("/?type=GAME").get_data(as_text=True)

    # Assert
    assert "Doom" in html
    assert "Arrival" not in html


def test_ui_duplicate_rating_shows_error_alert_and_preserves_score(client):
    # Arrange
    client.post("/media/add", data={"title": "Dune", "type": "BOOK"})
    client.post("/media/1/rate", data={"user_id": "bob", "score": "9"})

    # Act
    dup_html = client.post("/media/1/rate", data={"user_id": "bob", "score": "2"}, follow_redirects=True).get_data(as_text=True)
    api_item = client.get("/api/media/1").get_json()

    # Assert
    assert "alert-error" in dup_html
    assert api_item["ratings"] == [9]
