import os
from datetime import timedelta
from flask import Flask, send_from_directory
import config
from database import init_db
from routes.auth import auth_bp
from routes.opportunities import opp_bp

# ── App factory ────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder=None)
app.secret_key = config.SECRET_KEY

# Session lifetime settings
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=config.REMEMBER_ME_DAYS)
app.config["SESSION_COOKIE_HTTPONLY"]    = True
app.config["SESSION_COOKIE_SAMESITE"]   = "Lax"

# ── Blueprints ─────────────────────────────────────────────────────────────────
app.register_blueprint(auth_bp)
app.register_blueprint(opp_bp)

# ── Serve frontend static files ────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "sky")


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "admin.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# ── Init DB & run ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("[OK] Database initialised.")
    print("[START] Qatar Foundation Admin Portal running at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
