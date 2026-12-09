from flask import Flask, flash, redirect, url_for
from config import Config
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.civic_routes import civic_bp
from routes.cyber_routes import cyber_bp
from routes.admin_routes import admin_bp
from routes.analytics_routes import analytics_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(civic_bp)
    app.register_blueprint(cyber_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(analytics_bp)
    # More blueprints (admin, analytics...) get added here in later steps

    @app.errorhandler(413)
    def file_too_large(e):
        flash("The uploaded file is too large (maximum 5 MB).", "error")
        return redirect(url_for("civic.report_issue"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, use_reloader=False)