from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from app.services import (
    DEFAULT_USER_ID,
    DuplicateRatingError,
    InvalidMediaDataError,
    InvalidRatingError,
    MediaNotFoundError,
    get_media_service,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")
ui_bp = Blueprint("ui", __name__)


# --- API Error Handlers ---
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


# --- API Endpoints ---
@api_bp.route("/media", methods=["POST"])
def create_media():
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    media_type = data.get("type")

    service = get_media_service()
    item = service.create(title, media_type)
    return jsonify(item.to_dict()), 201


@api_bp.route("/media", methods=["GET"])
def list_media():
    media_type = request.args.get("type")
    service = get_media_service()
    items = service.get_all(media_type=media_type)
    return jsonify([item.to_dict() for item in items]), 200


@api_bp.route("/media/<int:media_id>", methods=["GET"])
def get_media(media_id: int):
    service = get_media_service()
    item = service.get_by_id(media_id)
    return jsonify(item.to_dict()), 200


@api_bp.route("/media/<int:media_id>/ratings", methods=["POST"])
def add_rating(media_id: int):
    data = request.get_json(silent=True) or {}
    score = data.get("score") if "score" in data else data.get("rating")
    raw_user_id = data.get("user_id")
    user_id = str(raw_user_id).strip() if raw_user_id and str(raw_user_id).strip() else DEFAULT_USER_ID

    service = get_media_service()
    item = service.add_rating(media_id=media_id, score=score, user_id=user_id)
    return jsonify(item.to_dict()), 201


@api_bp.route("/media/<int:media_id>/average", methods=["GET"])
def get_average_rating(media_id: int):
    service = get_media_service()
    item = service.get_by_id(media_id)
    return jsonify({"average": item.average_rating}), 200


# --- UI Views ---
@ui_bp.route("/")
def index():
    media_type = request.args.get("type")
    service = get_media_service()
    items = service.get_all(media_type=media_type)
    return render_template("index.html", items=items, selected_type=media_type)


@ui_bp.route("/media/add", methods=["GET", "POST"])
def add_media():
    if request.method == "POST":
        title = request.form.get("title")
        media_type = request.form.get("type")
        service = get_media_service()
        try:
            item = service.create(title=title, media_type=media_type)
            flash("Media item added successfully!", "success")
            return redirect(url_for("ui.media_detail", media_id=item.id))
        except InvalidMediaDataError as e:
            flash(str(e), "error")
            return (
                render_template("add_media.html", title=title, media_type=media_type),
                400,
            )
    return render_template("add_media.html")


@ui_bp.route("/media/<int:media_id>", methods=["GET", "POST"])
def media_detail(media_id: int):
    service = get_media_service()
    if request.method == "POST":
        return rate_media(media_id)

    try:
        item = service.get_by_id(media_id)
        return render_template("media_detail.html", item=item)
    except MediaNotFoundError:
        abort(404)


@ui_bp.route("/media/<int:media_id>/rate", methods=["POST"])
def rate_media(media_id: int):
    raw_score = request.form.get("score")
    raw_user_id = request.form.get("user_id")
    user_id = raw_user_id.strip() if raw_user_id and raw_user_id.strip() else DEFAULT_USER_ID
    service = get_media_service()
    try:
        if raw_score is None or not raw_score.strip().lstrip("-").isdigit():
            raise InvalidRatingError("Rating score must be an integer between 1 and 10.")
        score = int(raw_score)
        service.add_rating(media_id=media_id, score=score, user_id=user_id)
        flash("Rating submitted successfully!", "success")
    except (InvalidRatingError, DuplicateRatingError) as e:
        flash(str(e), "error")
    except MediaNotFoundError:
        abort(404)
    return redirect(url_for("ui.media_detail", media_id=media_id))
