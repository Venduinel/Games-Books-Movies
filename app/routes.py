from flask import Blueprint, jsonify, request
from app.services import (
    DuplicateRatingError,
    InvalidMediaDataError,
    InvalidRatingError,
    MediaNotFoundError,
    get_media_service,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.errorhandler(InvalidRatingError)
@api_bp.errorhandler(InvalidMediaDataError)
def handle_bad_request(error: Exception):
    return jsonify({"error": str(error)}), 400


@api_bp.errorhandler(DuplicateRatingError)
def handle_conflict(error: Exception):
    return jsonify({"error": str(error)}), 409


@api_bp.errorhandler(MediaNotFoundError)
def handle_not_found(error: Exception):
    return jsonify({"error": str(error)}), 404


@api_bp.route("/media", methods=["POST"])
def create_media():
    """Create a new media item."""
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    media_type = data.get("type")

    service = get_media_service()
    item = service.create(title, media_type)
    return jsonify(item.to_dict()), 201


@api_bp.route("/media", methods=["GET"])
def list_media():
    """List all media items, optionally filtered by type."""
    media_type = request.args.get("type")
    service = get_media_service()
    items = service.get_all(media_type=media_type)
    return jsonify([item.to_dict() for item in items]), 200


@api_bp.route("/media/<int:media_id>", methods=["GET"])
def get_media(media_id: int):
    """Get a single media item by ID."""
    service = get_media_service()
    item = service.get_by_id(media_id)
    return jsonify(item.to_dict()), 200


@api_bp.route("/media/<int:media_id>/ratings", methods=["POST"])
def add_rating(media_id: int):
    """Add a rating to a media item."""
    data = request.get_json(silent=True) or {}
    score = data.get("score") if "score" in data else data.get("rating")

    service = get_media_service()
    item = service.add_rating(media_id=media_id, score=score)
    return jsonify(item.to_dict()), 201


@api_bp.route("/media/<int:media_id>/average", methods=["GET"])
def get_average_rating(media_id: int):
    """Get the average rating for a media item."""
    service = get_media_service()
    item = service.get_by_id(media_id)
    return jsonify({"average": item.average_rating}), 200
