import re
from flask import Blueprint, render_template, request, flash, session, jsonify
from db import get_db
from utils import login_required
from services.risk_scoring import calculate, RESULT_LABELS
from services.threat_analyzer import analyze_message, analyze_url

cyber_bp = Blueprint("cyber", __name__)

VALID_ANSWERS = {"yes", "sometimes", "no"}


def load_questions():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM assessment_questions ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def load_history(user_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """SELECT score, result, main_concern, taken_at
           FROM assessment_results WHERE user_id = %s
           ORDER BY taken_at DESC LIMIT 5""",
        (user_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


@cyber_bp.route("/risk-assessment", methods=["GET", "POST"])
@login_required
def risk_assessment():
    questions = load_questions()

    if request.method == "POST":
        answers = {}
        for q in questions:
            value = request.form.get(f"q{q['id']}", "")
            if value in VALID_ANSWERS:
                answers[q["id"]] = value

        if len(answers) != len(questions):
            flash("Please answer every question.", "error")
            return render_template("risk_assessment.html", questions=questions,
                                   answers=answers, result=None,
                                   history=load_history(session["user_id"]),
                                   labels=RESULT_LABELS)

        result = calculate(questions, answers)

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO assessment_results (user_id, score, result, main_concern)
               VALUES (%s, %s, %s, %s)""",
            (session["user_id"], result["score"], result["result"],
             result["main_concern"]),
        )
        conn.commit()
        cur.close()
        conn.close()

        return render_template("risk_assessment.html", questions=questions,
                               answers=answers, result=result,
                               history=load_history(session["user_id"]),
                               labels=RESULT_LABELS)

    return render_template("risk_assessment.html", questions=questions,
                           answers={}, result=None,
                           history=load_history(session["user_id"]),
                           labels=RESULT_LABELS)

# ------------------------------------------------------------------
# Digital Threat Analyzer
# ------------------------------------------------------------------
def redact(text):
    """Remove long numbers (possible OTPs/cards) and URL query strings."""
    text = re.sub(r"\d{4,}", "####", text)
    text = re.sub(r"\?[^\s]*", "?…", text)
    return " ".join(text.split())[:200]


def load_threat_history(user_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """SELECT input_type, input_excerpt, risk_level, checked_at
           FROM threat_checks WHERE user_id = %s
           ORDER BY checked_at DESC LIMIT 5""",
        (user_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


@cyber_bp.route("/threat-analyzer")
@login_required
def threat_analyzer():
    return render_template("threat_analyzer.html",
                           history=load_threat_history(session["user_id"]))


@cyber_bp.route("/api/analyze", methods=["POST"])
def api_analyze():
    if "user_id" not in session:
        return jsonify(error="Please log in again."), 401

    data = request.get_json(silent=True) or {}
    kind = data.get("type")
    content = (data.get("content") or "").strip()

    if kind not in ("message", "url"):
        return jsonify(error="Invalid request."), 400
    if not content:
        return jsonify(error="Please enter something to analyze."), 400
    if len(content) > 2000:
        return jsonify(error="Text is too long (maximum 2000 characters)."), 400

    if kind == "message":
        result = analyze_message(content)
    else:
        result = analyze_url(content)
        if result is None:
            return jsonify(error="That does not look like a valid web address."), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO threat_checks
           (user_id, input_type, input_excerpt, risk_level, indicators)
           VALUES (%s, %s, %s, %s, %s)""",
        (session["user_id"], kind, redact(content), result["risk_level"],
         "; ".join(i["title"] for i in result["indicators"])[:1000]),
    )
    conn.commit()
    cur.close()
    conn.close()

    return jsonify(result)

# ------------------------------------------------------------------
# Awareness Centre (lessons + quiz)
# ------------------------------------------------------------------
@cyber_bp.route("/awareness", methods=["GET", "POST"])
@login_required
def awareness():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, title, category, content FROM lessons ORDER BY id")
    lessons = cur.fetchall()
    cur.execute("SELECT * FROM quiz_questions ORDER BY id")
    questions = cur.fetchall()

    result = None
    if request.method == "POST":
        picked = {}
        for q in questions:
            v = request.form.get(f"q{q['id']}", "")
            if v in ("a", "b", "c", "d"):
                picked[q["id"]] = v

        if len(picked) != len(questions):
            flash("Please answer every question.", "error")
        else:
            review = []
            score = 0
            for q in questions:
                ok = picked[q["id"]] == q["correct_option"]
                score += 1 if ok else 0
                review.append({
                    "question": q["question_text"],
                    "your": q["option_" + picked[q["id"]]],
                    "correct": q["option_" + q["correct_option"]],
                    "ok": ok,
                    "explanation": q["explanation"],
                })
            cur.execute(
                "INSERT INTO quiz_attempts (user_id, score, total) VALUES (%s, %s, %s)",
                (session["user_id"], score, len(questions)),
            )
            conn.commit()
            result = {"score": score, "total": len(questions), "review": review}

    cur.execute(
        """SELECT score, total, attempted_at FROM quiz_attempts
           WHERE user_id = %s ORDER BY attempted_at DESC LIMIT 5""",
        (session["user_id"],),
    )
    history = cur.fetchall()
    cur.execute(
        "SELECT MAX(score) AS best FROM quiz_attempts WHERE user_id = %s",
        (session["user_id"],),
    )
    best = cur.fetchone()["best"]
    cur.close()
    conn.close()

    return render_template("awareness_centre.html", lessons=lessons,
                           questions=questions, result=result,
                           history=history, best=best)