from flask import Blueprint, request, jsonify, session
from database import get_db

opp_bp = Blueprint("opportunities", __name__, url_prefix="/api/opportunities")

REQUIRED_FIELDS = ["name", "duration", "start_date", "description", "skills", "category", "future_opportunities"]


def _require_login():
    """Return (admin_id, None) or (None, error_response)."""
    admin_id = session.get("admin_id")
    if not admin_id:
        return None, (jsonify({"error": "Authentication required."}), 401)
    return admin_id, None


def _opp_to_dict(row):
    return {
        "id":                   row["id"],
        "admin_id":             row["admin_id"],
        "name":                 row["name"],
        "duration":             row["duration"],
        "start_date":           row["start_date"],
        "description":          row["description"],
        "skills":               row["skills"],
        "category":             row["category"],
        "future_opportunities": row["future_opportunities"],
        "max_applicants":       row["max_applicants"],
        "created_at":           row["created_at"],
    }


# ── US-2.1  View All Opportunities ───────────────────────────────────────────
@opp_bp.route("", methods=["GET"])
def list_opportunities():
    admin_id, err = _require_login()
    if err:
        return err

    db   = get_db()
    rows = db.execute(
        "SELECT * FROM opportunities WHERE admin_id = ? ORDER BY created_at DESC",
        (admin_id,),
    ).fetchall()
    db.close()

    return jsonify({"opportunities": [_opp_to_dict(r) for r in rows]}), 200


# ── US-2.2  Add New Opportunity ──────────────────────────────────────────────
@opp_bp.route("", methods=["POST"])
def create_opportunity():
    admin_id, err = _require_login()
    if err:
        return err

    data = request.get_json(force=True)

    # Validate required fields
    for field in REQUIRED_FIELDS:
        if not (data.get(field) or "").strip():
            return jsonify({"error": f"Field '{field}' is required."}), 400

    db = get_db()
    cursor = db.execute(
        """INSERT INTO opportunities
           (admin_id, name, duration, start_date, description, skills, category, future_opportunities, max_applicants)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            admin_id,
            data["name"].strip(),
            data["duration"].strip(),
            data["start_date"].strip(),
            data["description"].strip(),
            data["skills"].strip(),
            data["category"].strip(),
            data["future_opportunities"].strip(),
            data.get("max_applicants") or None,
        ),
    )
    db.commit()
    new_id = cursor.lastrowid
    row = db.execute("SELECT * FROM opportunities WHERE id = ?", (new_id,)).fetchone()
    db.close()

    return jsonify({"message": "Opportunity created.", "opportunity": _opp_to_dict(row)}), 201


# ── US-2.4  View Opportunity Details ─────────────────────────────────────────
@opp_bp.route("/<int:opp_id>", methods=["GET"])
def get_opportunity(opp_id):
    admin_id, err = _require_login()
    if err:
        return err

    db  = get_db()
    row = db.execute(
        "SELECT * FROM opportunities WHERE id = ? AND admin_id = ?",
        (opp_id, admin_id),
    ).fetchone()
    db.close()

    if not row:
        return jsonify({"error": "Opportunity not found."}), 404

    return jsonify({"opportunity": _opp_to_dict(row)}), 200


# ── US-2.5  Edit Opportunity ──────────────────────────────────────────────────
@opp_bp.route("/<int:opp_id>", methods=["PUT"])
def update_opportunity(opp_id):
    admin_id, err = _require_login()
    if err:
        return err

    db  = get_db()
    row = db.execute(
        "SELECT * FROM opportunities WHERE id = ? AND admin_id = ?",
        (opp_id, admin_id),
    ).fetchone()

    if not row:
        db.close()
        return jsonify({"error": "Opportunity not found."}), 404

    data = request.get_json(force=True)

    # Validate required fields
    for field in REQUIRED_FIELDS:
        if not (data.get(field) or "").strip():
            db.close()
            return jsonify({"error": f"Field '{field}' is required."}), 400

    db.execute(
        """UPDATE opportunities
           SET name=?, duration=?, start_date=?, description=?, skills=?, category=?,
               future_opportunities=?, max_applicants=?
           WHERE id = ? AND admin_id = ?""",
        (
            data["name"].strip(),
            data["duration"].strip(),
            data["start_date"].strip(),
            data["description"].strip(),
            data["skills"].strip(),
            data["category"].strip(),
            data["future_opportunities"].strip(),
            data.get("max_applicants") or None,
            opp_id,
            admin_id,
        ),
    )
    db.commit()
    updated = db.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    db.close()

    return jsonify({"message": "Opportunity updated.", "opportunity": _opp_to_dict(updated)}), 200


# ── US-2.6  Delete Opportunity ────────────────────────────────────────────────
@opp_bp.route("/<int:opp_id>", methods=["DELETE"])
def delete_opportunity(opp_id):
    admin_id, err = _require_login()
    if err:
        return err

    db  = get_db()
    row = db.execute(
        "SELECT * FROM opportunities WHERE id = ? AND admin_id = ?",
        (opp_id, admin_id),
    ).fetchone()

    if not row:
        db.close()
        return jsonify({"error": "Opportunity not found or access denied."}), 404

    db.execute("DELETE FROM opportunities WHERE id = ? AND admin_id = ?", (opp_id, admin_id))
    db.commit()
    db.close()

    return jsonify({"message": "Opportunity deleted."}), 200
