from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import get_db
import re

main_bp = Blueprint("main", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@main_bp.route("/")
def home():
    return render_template("home.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        message = request.form.get("message", "").strip()

        error = None
        if len(name) < 2 or len(name) > 100:
            error = "Please enter your name."
        elif not EMAIL_RE.match(email) or len(email) > 120:
            error = "Please enter a valid email address."
        elif len(message) < 10:
            error = "Message must be at least 10 characters."
        elif len(message) > 2000:
            error = "Message is too long (maximum 2000 characters)."

        if error:
            flash(error, "error")
            return render_template("contact.html", form=request.form)

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO contact_messages (name, email, message) VALUES (%s, %s, %s)",
            (name, email, message),
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Thank you! Your message has been sent.", "success")
        return redirect(url_for("main.contact"))

    return render_template("contact.html", form={})