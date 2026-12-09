import os
import uuid
from datetime import datetime
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, session, send_from_directory, abort, current_app,
                   jsonify)
from db import get_db
from utils import login_required
from services.image_classifier import classify, MIN_CONFIDENCE

civic_bp = Blueprint("civic", __name__)

CATEGORIES = {
    "pothole": "Pothole / Damaged road",
    "streetlight": "Broken streetlight",
    "garbage": "Illegal garbage dumping",
    "water_leakage": "Water leakage",
    "other": "Other",
}

STATUS_LABELS = {
    "submitted": "Submitted",
    "under_review": "Under review",
    "in_progress": "In progress",
    "resolved": "Resolved",
    "rejected": "Rejected",
}


def detect_image_ext(file_storage):
    """Check the real file content (not the filename). Returns 'jpg', 'png' or None."""
    head = file_storage.stream.read(12)
    file_storage.stream.seek(0)
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    return None


def parse_coord(value, low, high):
    """Return float within range, or None if empty/invalid."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    return num if low <= num <= high else None


# ------------------------------------------------------------------
# Report an issue
# ------------------------------------------------------------------
@civic_bp.route("/report-issue", methods=["GET", "POST"])
@login_required
def report_issue():
    if request.method == "GET":
        pre = request.args.get("category", "")
        form = {"category": pre} if pre in CATEGORIES else {}
        return render_template("report_issue.html", categories=CATEGORIES, form=form)

    category = request.form.get("category", "")
    description = request.form.get("description", "").strip()
    address = request.form.get("address", "").strip()
    lat = parse_coord(request.form.get("latitude"), -90, 90)
    lng = parse_coord(request.form.get("longitude"), -180, 180)
    photo = request.files.get("photo")
    ai_category = request.form.get("ai_category", "")
    if ai_category not in CATEGORIES:
        ai_category = None

    # ---- Validation ----
    error = None
    if category not in CATEGORIES:
        error = "Please choose a valid category."
    elif len(description) < 10:
        error = "Please describe the problem (at least 10 characters)."
    elif len(description) > 1000:
        error = "Description is too long (maximum 1000 characters)."
    elif not address and (lat is None or lng is None):
        error = "Please enter an address or use your current location."
    elif len(address) > 255:
        error = "Address is too long."

    image_ext = None
    has_photo = photo and photo.filename
    if not error and has_photo:
        image_ext = detect_image_ext(photo)
        if image_ext is None:
            error = "Only JPG or PNG photos are allowed."

    if error:
        flash(error, "error")
        return render_template("report_issue.html", categories=CATEGORIES,
                               form=request.form)

    # ---- Save photo (random filename, never the user's filename) ----
    saved_name = None
    if has_photo:
        os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
        saved_name = f"{uuid.uuid4().hex}.{image_ext}"
        photo.save(os.path.join(current_app.config["UPLOAD_FOLDER"], saved_name))

    # ---- Save complaint ----
        conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO complaints
               (complaint_no, user_id, category, ai_suggested_category,
                description, address, latitude, longitude)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            ("TMP-" + uuid.uuid4().hex[:12], session["user_id"], category,
             ai_category, description, address or None, lat, lng),
        )
        complaint_id = cur.lastrowid
        complaint_no = f"CS-{datetime.now().year}-{complaint_id:04d}"
        cur.execute("UPDATE complaints SET complaint_no=%s WHERE id=%s",
                    (complaint_no, complaint_id))

        if saved_name:
            cur.execute(
                "INSERT INTO complaint_images (complaint_id, image_path) VALUES (%s, %s)",
                (complaint_id, saved_name),
            )

        cur.execute(
            """INSERT INTO complaint_status_history
               (complaint_id, old_status, new_status, changed_by, remarks)
               VALUES (%s, NULL, 'submitted', %s, 'Complaint submitted')""",
            (complaint_id, session["user_id"]),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        if saved_name:
            try:
                os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], saved_name))
            except OSError:
                pass
        flash("Something went wrong while saving your complaint. Please try again.", "error")
        return render_template("report_issue.html", categories=CATEGORIES,
                               form=request.form)
    finally:
        cur.close()
        conn.close()

    flash(f"Complaint submitted! Your complaint ID is {complaint_no}.", "success")
    return redirect(url_for("civic.my_complaints"))


# ------------------------------------------------------------------
# My complaints
# ------------------------------------------------------------------
@civic_bp.route("/my-complaints")
@login_required
def my_complaints():
    status = request.args.get("status", "")

    sql = """SELECT c.*,
                    (SELECT i.image_path FROM complaint_images i
                     WHERE i.complaint_id = c.id LIMIT 1) AS image_path
             FROM complaints c
             WHERE c.user_id = %s"""
    params = [session["user_id"]]
    if status in STATUS_LABELS:
        sql += " AND c.status = %s"
        params.append(status)
    sql += " ORDER BY c.created_at DESC"

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    complaints = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("my_complaints.html", complaints=complaints,
                           categories=CATEGORIES, statuses=STATUS_LABELS,
                           current_status=status)


# ------------------------------------------------------------------
# Serve uploaded photos (owner or admin only)
# ------------------------------------------------------------------
@civic_bp.route("/uploads/complaints/<filename>")
@login_required
def complaint_image(filename):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """SELECT c.user_id FROM complaint_images i
           JOIN complaints c ON c.id = i.complaint_id
           WHERE i.image_path = %s""",
        (filename,),
    )
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        abort(404)
    if row["user_id"] != session["user_id"] and session.get("role") != "admin":
        abort(403)

    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)

# ------------------------------------------------------------------
# Civic issues map
# ------------------------------------------------------------------
@civic_bp.route("/issues-map")
@login_required
def issues_map():
    return render_template("issues_map.html", categories=CATEGORIES,
                           statuses=STATUS_LABELS)


@civic_bp.route("/api/map-issues")
def api_map_issues():
    if "user_id" not in session:
        return jsonify(error="Please log in again."), 401

    sql = """SELECT complaint_no, category, status, address,
                    latitude, longitude, created_at
             FROM complaints
             WHERE latitude IS NOT NULL AND longitude IS NOT NULL"""
    params = []
    category = request.args.get("category", "")
    status = request.args.get("status", "")
    if category in CATEGORIES:
        sql += " AND category = %s"
        params.append(category)
    if status in STATUS_LABELS:
        sql += " AND status = %s"
        params.append(status)
    sql += " ORDER BY created_at DESC LIMIT 500"

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return jsonify([{
        "id": r["complaint_no"],
        "category": CATEGORIES[r["category"]],
        "status": r["status"],
        "status_label": STATUS_LABELS[r["status"]],
        "address": r["address"] or "",
        "date": r["created_at"].strftime("%d %b %Y"),
        "lat": float(r["latitude"]),
        "lng": float(r["longitude"]),
    } for r in rows])

# ------------------------------------------------------------------
# AI photo analysis
# ------------------------------------------------------------------
@civic_bp.route("/ai-analysis")
@login_required
def ai_analysis():
    return render_template("ai_analysis.html")


@civic_bp.route("/api/classify-image", methods=["POST"])
def api_classify_image():
    if "user_id" not in session:
        return jsonify(error="Please log in again."), 401

    photo = request.files.get("photo")
    if not photo or not photo.filename:
        return jsonify(error="Please choose a photo."), 400
    if detect_image_ext(photo) is None:
        return jsonify(error="Only JPG or PNG photos are allowed."), 400

    result = classify(photo.stream.read())
    if not result["available"]:
        return jsonify(available=False)

    preds = [{"key": k, "label": CATEGORIES[k], "confidence": round(p * 100)}
             for k, p in result["predictions"] if k in CATEGORIES]

    suggestion = None
    if preds and preds[0]["confidence"] >= MIN_CONFIDENCE * 100:
        suggestion = preds[0]

    return jsonify(available=True, suggestion=suggestion, predictions=preds)