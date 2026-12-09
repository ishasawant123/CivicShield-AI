from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, session, abort)
from db import get_db
from utils import login_required, admin_required
from routes.civic_routes import CATEGORIES, STATUS_LABELS

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
@admin_required
def admin_dashboard():
    status = request.args.get("status", "")
    category = request.args.get("category", "")

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("""SELECT COUNT(*) AS total,
                          COALESCE(SUM(status IN ('submitted','under_review','in_progress')),0) AS pending,
                          COALESCE(SUM(status = 'resolved'),0) AS resolved
                   FROM complaints""")
    stats = cur.fetchone()
    cur.execute("SELECT COUNT(*) AS n FROM users")
    stats["users"] = cur.fetchone()["n"]
    cur.execute("SELECT COUNT(*) AS n FROM contact_messages")
    stats["messages"] = cur.fetchone()["n"]

    sql = """SELECT c.id, c.complaint_no, c.category, c.status, c.address,
                    c.created_at, u.full_name
             FROM complaints c JOIN users u ON u.id = c.user_id WHERE 1=1"""
    params = []
    if status in STATUS_LABELS:
        sql += " AND c.status = %s"
        params.append(status)
    if category in CATEGORIES:
        sql += " AND c.category = %s"
        params.append(category)
    sql += " ORDER BY c.created_at DESC LIMIT 100"
    cur.execute(sql, params)
    complaints = cur.fetchall()

    cur.execute("""SELECT id, full_name, email, role, created_at
                   FROM users ORDER BY created_at DESC LIMIT 20""")
    users = cur.fetchall()
    cur.execute("""SELECT name, email, message, created_at
                   FROM contact_messages ORDER BY created_at DESC LIMIT 10""")
    messages = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("admin_dashboard.html", stats=stats,
                           complaints=complaints, users=users,
                           messages=messages, 
                           categories=CATEGORIES, statuses=STATUS_LABELS,
                           current_status=status, current_category=category)


@admin_bp.route("/complaint/<int:complaint_id>", methods=["GET", "POST"])
@login_required
@admin_required
def complaint_detail(complaint_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("""SELECT c.*, u.full_name, u.email FROM complaints c
                   JOIN users u ON u.id = c.user_id WHERE c.id = %s""",
                (complaint_id,))
    complaint = cur.fetchone()
    if not complaint:
        cur.close()
        conn.close()
        abort(404)

    if request.method == "POST":
        new_status = request.form.get("status", "")
        remarks = request.form.get("remarks", "").strip()[:255]

        if new_status not in STATUS_LABELS:
            flash("Please choose a valid status.", "error")
        elif new_status == complaint["status"] and not remarks:
            flash("Nothing changed.", "info")
        else:
            cur.execute("UPDATE complaints SET status = %s WHERE id = %s",
                        (new_status, complaint_id))
            cur.execute(
                """INSERT INTO complaint_status_history
                   (complaint_id, old_status, new_status, changed_by, remarks)
                   VALUES (%s, %s, %s, %s, %s)""",
                (complaint_id, complaint["status"], new_status,
                 session["user_id"], remarks or None),
            )
            conn.commit()
            flash("Status updated.", "success")
            cur.close()
            conn.close()
            return redirect(url_for("admin.complaint_detail",
                                    complaint_id=complaint_id))

    cur.execute("SELECT image_path FROM complaint_images WHERE complaint_id = %s",
                (complaint_id,))
    images = cur.fetchall()
    cur.execute("""SELECT h.old_status, h.new_status, h.remarks, h.changed_at,
                          u.full_name
                   FROM complaint_status_history h
                   JOIN users u ON u.id = h.changed_by
                   WHERE h.complaint_id = %s ORDER BY h.changed_at DESC, h.id DESC""",
                (complaint_id,))
    history = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("admin_complaint.html", c=complaint, images=images,
                           history=history, categories=CATEGORIES,
                           statuses=STATUS_LABELS)