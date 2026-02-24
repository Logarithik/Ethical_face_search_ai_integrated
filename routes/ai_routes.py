"""
routes/ai_routes.py
Flask Blueprint — all /ai/* endpoints for LLM-powered features.
"""

import json
import logging
from flask import Blueprint, request, jsonify, session, redirect, url_for, flash
from ai.llm_client import call_llm
from ai.prompts import (
    ASSISTANT_SYSTEM_PROMPT,
    REMOVAL_SYSTEM_PROMPT,
    RISK_SYSTEM_PROMPT,
    get_assistant_user_prompt,
    get_removal_request_prompt,
    get_risk_explanation_prompt,
)
from ai.safety_rules import is_safe_input, sanitize_input

logger = logging.getLogger(__name__)
ai_bp = Blueprint("ai", __name__, url_prefix="/ai")


# ─────────────────────────────────────────────────────────────────────────────
# Helper: require login for all AI routes
# ─────────────────────────────────────────────────────────────────────────────
def require_login():
    if "user_id" not in session:
        return jsonify({"error": "Authentication required.", "success": False}), 401
    return None


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE 1 — AI Privacy Assistant (chatbot)
# POST /ai/assistant
# Body: { "question": "..." }
# ─────────────────────────────────────────────────────────────────────────────
@ai_bp.route("/assistant", methods=["POST"])
def assistant():
    """Answer user questions about privacy, image misuse, and digital rights."""
    auth_error = require_login()
    if auth_error:
        return auth_error

    data     = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    # Safety check
    safe, reason = is_safe_input(question)
    if not safe:
        return jsonify({"success": False, "response": reason}), 200

    clean_question = sanitize_input(question)
    logger.info("AI assistant request — user_id: %s", session.get("user_id"))

    response_text = call_llm(
        system_prompt=ASSISTANT_SYSTEM_PROMPT,
        user_message=get_assistant_user_prompt(clean_question),
        max_tokens=600,
    )

    return jsonify({"success": True, "response": response_text})


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE 2 — Generate Privacy Removal Request
# POST /ai/generate_removal
# Body: { "match_id": 123 }
# ─────────────────────────────────────────────────────────────────────────────
@ai_bp.route("/generate_removal", methods=["POST"])
def generate_removal():
    """Auto-generate a professional privacy removal request email."""
    auth_error = require_login()
    if auth_error:
        return auth_error

    data     = request.get_json(silent=True) or {}
    match_id = data.get("match_id")

    if not match_id:
        return jsonify({"success": False, "error": "match_id is required."}), 400

    # Fetch match from DB
    try:
        import sqlite3
        conn = sqlite3.connect("privacy_system.db")
        conn.row_factory = sqlite3.Row
        match = conn.execute(
            """SELECT fm.source_url, fm.similarity_score, u.username
               FROM found_matches fm
               JOIN user_photos up ON fm.user_photo_id = up.id
               JOIN users u ON up.user_id = u.id
               WHERE fm.id = ? AND up.user_id = ?""",
            (match_id, session["user_id"]),
        ).fetchone()
        conn.close()
    except Exception as exc:
        logger.error("DB error in generate_removal: %s", exc)
        return jsonify({"success": False, "error": "Database error. Please try again."}), 500

    if not match:
        return jsonify({"success": False, "error": "Match not found or access denied."}), 404

    prompt = get_removal_request_prompt(
        username=match["username"],
        source_url=match["source_url"],
        similarity_score=match["similarity_score"],
    )

    logger.info("Generating removal request — match_id: %s, user_id: %s", match_id, session.get("user_id"))

    removal_text = call_llm(
        system_prompt=REMOVAL_SYSTEM_PROMPT,
        user_message=prompt,
        max_tokens=800,
    )

    return jsonify({
        "success":      True,
        "removal_text": removal_text,
        "source_url":   match["source_url"],
    })


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE 3 — AI Privacy Risk Explanation
# POST /ai/risk_explain
# Body: { "match_id": 123 }
# ─────────────────────────────────────────────────────────────────────────────
@ai_bp.route("/risk_explain", methods=["POST"])
def risk_explain():
    """Explain the privacy risk level of a found match in plain language."""
    auth_error = require_login()
    if auth_error:
        return auth_error

    data     = request.get_json(silent=True) or {}
    match_id = data.get("match_id")

    if not match_id:
        return jsonify({"success": False, "error": "match_id is required."}), 400

    # Fetch match from DB
    try:
        import sqlite3
        conn = sqlite3.connect("privacy_system.db")
        conn.row_factory = sqlite3.Row
        match = conn.execute(
            """SELECT fm.source_url, fm.similarity_score
               FROM found_matches fm
               JOIN user_photos up ON fm.user_photo_id = up.id
               WHERE fm.id = ? AND up.user_id = ?""",
            (match_id, session["user_id"]),
        ).fetchone()
        conn.close()
    except Exception as exc:
        logger.error("DB error in risk_explain: %s", exc)
        return jsonify({"success": False, "error": "Database error. Please try again."}), 500

    if not match:
        return jsonify({"success": False, "error": "Match not found or access denied."}), 404

    prompt = get_risk_explanation_prompt(
        similarity_score=match["similarity_score"],
        source_url=match["source_url"],
    )

    logger.info("Risk explanation requested — match_id: %s, user_id: %s", match_id, session.get("user_id"))

    raw_response = call_llm(
        system_prompt=RISK_SYSTEM_PROMPT,
        user_message=prompt,
        max_tokens=400,
    )

    # Parse JSON from LLM response
    try:
        # Strip markdown code fences if present
        clean = raw_response.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        risk_data = json.loads(clean)
    except (json.JSONDecodeError, ValueError):
        # Fallback: return raw text if JSON parsing fails
        risk_data = {
            "risk_level":       "Unknown",
            "explanation":      raw_response,
            "suggested_action": "Please review the match manually.",
        }

    return jsonify({"success": True, **risk_data})


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE 4 — Save Edited Removal Request to DB
# POST /ai/save_removal
# Body: { "match_id": 123, "removal_text": "..." }
# ─────────────────────────────────────────────────────────────────────────────
@ai_bp.route("/save_removal", methods=["POST"])
def save_removal():
    """Save a user-edited AI-generated removal request back to the database."""
    auth_error = require_login()
    if auth_error:
        return auth_error

    data         = request.get_json(silent=True) or {}
    match_id     = data.get("match_id")
    removal_text = data.get("removal_text", "").strip()

    if not match_id or not removal_text:
        return jsonify({"success": False, "error": "match_id and removal_text are required."}), 400

    try:
        import sqlite3
        conn = sqlite3.connect("privacy_system.db")
        conn.row_factory = sqlite3.Row

        # Verify match belongs to this user
        match = conn.execute(
            """SELECT fm.id FROM found_matches fm
               JOIN user_photos up ON fm.user_photo_id = up.id
               WHERE fm.id = ? AND up.user_id = ?""",
            (match_id, session["user_id"]),
        ).fetchone()

        if not match:
            conn.close()
            return jsonify({"success": False, "error": "Match not found or access denied."}), 404

        # Upsert into privacy_requests with the AI-generated text as notes
        existing = conn.execute(
            "SELECT id FROM privacy_requests WHERE match_id = ?", (match_id,)
        ).fetchone()

        if existing:
            conn.execute(
                "UPDATE privacy_requests SET notes = ?, updated_at = CURRENT_TIMESTAMP WHERE match_id = ?",
                (removal_text, match_id),
            )
        else:
            conn.execute(
                "INSERT INTO privacy_requests (match_id, request_type, notes) VALUES (?, ?, ?)",
                (match_id, "removal", removal_text),
            )

        conn.commit()
        conn.close()
        logger.info("Removal request saved — match_id: %s, user_id: %s", match_id, session.get("user_id"))
        return jsonify({"success": True, "message": "Removal request saved successfully."})

    except Exception as exc:
        logger.error("DB error in save_removal: %s", exc)
        return jsonify({"success": False, "error": "Database error. Please try again."}), 500
