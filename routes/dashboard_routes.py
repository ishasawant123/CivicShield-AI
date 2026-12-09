from flask import Blueprint, render_template, session
from db import get_db
from utils import login_required

dashboard_bp = Blueprint("dashboard", __name__)


def one(cur, sql, params):
    cur.execute(sql, params)
    return cur.fetchone()


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    # ---------- Urban Safety ----------
    urban = one(cur, """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(status = 'resolved'), 0) AS resolved,
               COALESCE(SUM(status IN ('submitted','under_review','in_progress')), 0) AS pending
        FROM complaints WHERE user_id = %s""", (uid,))

    cur.execute("""SELECT category, COUNT(*) AS n FROM complaints
                   WHERE user_id = %s GROUP BY category
                   ORDER BY n DESC LIMIT 3""", (uid,))
    top_categories = cur.fetchall()

    # ---------- Digital Safety ----------
    assess = one(cur, """SELECT COUNT(*) AS taken FROM assessment_results
                         WHERE user_id = %s""", (uid,))
    latest_assess = one(cur, """SELECT score, result, main_concern, taken_at
                                FROM assessment_results WHERE user_id = %s
                                ORDER BY taken_at DESC LIMIT 1""", (uid,))
    quiz = one(cur, """SELECT COUNT(*) AS attempts, MAX(score) AS best, MAX(total) AS total
                       FROM quiz_attempts WHERE user_id = %s""", (uid,))
    threats = one(cur, """SELECT COUNT(*) AS checked,
                                 COALESCE(SUM(risk_level = 'high'), 0) AS high
                          FROM threat_checks WHERE user_id = %s""", (uid,))

    # ---------- Recent activity (kept separate per module) ----------
    cur.execute("""SELECT complaint_no, category, status, created_at
                   FROM complaints WHERE user_id = %s
                   ORDER BY created_at DESC LIMIT 4""", (uid,))
    recent_complaints = cur.fetchall()

    cur.execute("""SELECT input_type, input_excerpt, risk_level, checked_at
                   FROM threat_checks WHERE user_id = %s
                   ORDER BY checked_at DESC LIMIT 4""", (uid,))
    recent_checks = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "dashboard.html", urban=urban, top_categories=top_categories,
        assess=assess, latest_assess=latest_assess, quiz=quiz, threats=threats,
        recent_complaints=recent_complaints, recent_checks=recent_checks,
    )