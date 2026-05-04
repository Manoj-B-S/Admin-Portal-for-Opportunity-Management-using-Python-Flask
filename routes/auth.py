import secrets
import re
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
import config
from database import get_db

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _admin_to_dict(row):
    return {"id": row["id"], "full_name": row["full_name"], "email": row["email"]}


# ── US-1.1  Sign Up ──────────────────────────────────────────────────────────
@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json(force=True)
    full_name = (data.get("full_name") or "").strip()
    email     = (data.get("email")     or "").strip()
    password  = (data.get("password")  or "").strip()
    confirm   = (data.get("confirm_password") or "").strip()

    # Validate
    if not full_name:
        return jsonify({"error": "Full name is required."}), 400
    if not email or not EMAIL_RE.match(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400
    if password != confirm:
        return jsonify({"error": "Passwords do not match."}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM admins WHERE email = ?", (email,)).fetchone()
    if existing:
        db.close()
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = generate_password_hash(password)
    db.execute(
        "INSERT INTO admins (full_name, email, password_hash) VALUES (?, ?, ?)",
        (full_name, email, pw_hash),
    )
    db.commit()
    db.close()

    return jsonify({"message": "Account created successfully. Please log in."}), 201


# ── US-1.2  Login ─────────────────────────────────────────────────────────────
@auth_bp.route("/login", methods=["POST"])
def login():
    data      = request.get_json(force=True)
    email     = (data.get("email")    or "").strip()
    password  = (data.get("password") or "").strip()
    remember  = bool(data.get("remember_me", False))

    if not email or not password:
        return jsonify({"error": "Invalid email or password."}), 401

    db = get_db()
    admin = db.execute("SELECT * FROM admins WHERE email = ?", (email,)).fetchone()
    db.close()

    if not admin or not check_password_hash(admin["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session.permanent = remember
    session["admin_id"]   = admin["id"]
    session["admin_email"] = admin["email"]
    session["admin_name"]  = admin["full_name"]

    return jsonify({
        "message": "Login successful.",
        "admin": _admin_to_dict(admin),
    }), 200


# ── US-1.2  Logout ────────────────────────────────────────────────────────────
@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out."}), 200


# ── US-1.2  Session check ─────────────────────────────────────────────────────
@auth_bp.route("/me", methods=["GET"])
def me():
    if "admin_id" not in session:
        return jsonify({"error": "Not authenticated."}), 401

    db = get_db()
    admin = db.execute("SELECT * FROM admins WHERE id = ?", (session["admin_id"],)).fetchone()
    db.close()

    if not admin:
        session.clear()
        return jsonify({"error": "Not authenticated."}), 401

    return jsonify({"admin": _admin_to_dict(admin)}), 200


# ── US-1.3  Forgot Password ───────────────────────────────────────────────────
@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data  = request.get_json(force=True)
    email = (data.get("email") or "").strip()

    # Always show success to protect privacy (US-1.3)
    SUCCESS = jsonify({"message": "If this email is registered, a reset link has been sent."}), 200

    if not email or not EMAIL_RE.match(email):
        return SUCCESS  # still 200 for privacy

    db = get_db()
    admin = db.execute("SELECT id FROM admins WHERE email = ?", (email,)).fetchone()

    if admin:
        token      = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=1)
        db.execute(
            "INSERT INTO password_resets (admin_id, token, expires_at) VALUES (?, ?, ?)",
            (admin["id"], token, expires_at.isoformat()),
        )
        db.commit()
        # In production you would email this link; for now just log it
        reset_url = f"http://127.0.0.1:5000/reset-password?token={token}"
        print(f"[RESET LINK] {email} → {reset_url}")

    db.close()
    return SUCCESS
