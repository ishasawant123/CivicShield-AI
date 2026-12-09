from datetime import date, datetime
from flask import Blueprint, render_template
from db import get_db
from utils import login_required
from routes.civic_routes import CATEGORIES, STATUS_LABELS
from services.risk_scoring import RESULT_LABELS

analytics_bp = Blueprint("analytics", __name__)


def fetch(cur, sql):
    cur.execute(sql)
    return cur.fetchall()


def last_six_months():
    y, m = date.today().year, date.today().month
    months = []
    for _ in range(6):
        months.append((y, m))
        m -= 1
        if m == 0:
            m, y = 12, y - 1
    return list(reversed(months))


@analytics_bp.route("/analytics")
@login_required
def analytics():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    # ---------------- Urban Safety ----------------
    by_cat = {r["category"]: r["n"] for r in fetch(
        cur, "SELECT category, COUNT(*) AS n FROM complaints GROUP BY category")}
    by_status = {r["status"]: r["n"] for r in fetch(
        cur, "SELECT status, COUNT(*) AS n FROM complaints GROUP BY status")}
    by_month = {r["ym"]: r["n"] for r in fetch(
        cur, """SELECT DATE_FORMAT(created_at, '%Y-%m') AS ym, COUNT(*) AS n
                FROM complaints
                WHERE created_at >= DATE_FORMAT(DATE_SUB(CURDATE(), INTERVAL 5 MONTH), '%Y-%m-01')
                GROUP BY ym""")}

    months = last_six_months()
    total_complaints = sum(by_cat.values())
    resolved = by_status.get("resolved", 0)

    # ---------------- Digital Safety ----------------
    by_result = {r["result"]: r["n"] for r in fetch(
        cur, "SELECT result, COUNT(*) AS n FROM assessment_results GROUP BY result")}
    concerns = fetch(
        cur, """SELECT main_concern, COUNT(*) AS n FROM assessment_results
                WHERE main_concern IS NOT NULL
                GROUP BY main_concern ORDER BY n DESC LIMIT 5""")
    by_risk = {r["risk_level"]: r["n"] for r in fetch(
        cur, "SELECT risk_level, COUNT(*) AS n FROM threat_checks GROUP BY risk_level")}

    avg_score = fetch(cur, "SELECT AVG(score) AS a FROM assessment_results")[0]["a"]
    quiz = fetch(cur, """SELECT COUNT(*) AS n, AVG(score / total * 100) AS pct
                         FROM quiz_attempts""")[0]

    cur.close()
    conn.close()

    data = {
        "categories": {
            "labels": [CATEGORIES[k] for k in CATEGORIES],
            "values": [by_cat.get(k, 0) for k in CATEGORIES],
        },
        "status": {
            "labels": [STATUS_LABELS[k] for k in STATUS_LABELS],
            "values": [by_status.get(k, 0) for k in STATUS_LABELS],
        },
        "months": {
            "labels": [datetime(y, m, 1).strftime("%b %Y") for y, m in months],
            "values": [by_month.get(f"{y}-{m:02d}", 0) for y, m in months],
        },
        "results": {
            "labels": [RESULT_LABELS[k] for k in RESULT_LABELS],
            "values": [by_result.get(k, 0) for k in RESULT_LABELS],
        },
        "concerns": {
            "labels": [c["main_concern"] for c in concerns],
            "values": [c["n"] for c in concerns],
        },
        "threats": {
            "labels": ["Low", "Medium", "High"],
            "values": [by_risk.get(k, 0) for k in ("low", "medium", "high")],
        },
    }

    summary = {
        "complaints": total_complaints,
        "resolution_rate": round(resolved / total_complaints * 100) if total_complaints else 0,
        "assessments": sum(by_result.values()),
        "avg_score": round(float(avg_score)) if avg_score is not None else None,
        "quiz_attempts": quiz["n"],
        "quiz_pct": round(float(quiz["pct"])) if quiz["pct"] is not None else None,
        "threat_checks": sum(by_risk.values()),
    }

    return render_template("analytics.html", data=data, summary=summary)