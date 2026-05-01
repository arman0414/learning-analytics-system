from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from database import create_student, delete_student, get_student, list_students

bp = Blueprint("students", __name__, url_prefix="/api/students")


def _conn():
    return current_app.config["CONN"]()


@bp.get("")
def all_students():
    conn = _conn()
    try:
        return jsonify(list_students(conn))
    finally:
        conn.close()


@bp.get("/<int:sid>")
def one_student(sid: int):
    conn = _conn()
    try:
        row = get_student(conn, sid)
        if not row:
            return jsonify({"error": "not found"}), 404
        return jsonify(row)
    finally:
        conn.close()


@bp.post("")
def add_student():
    data = request.get_json(force=True, silent=True) or {}
    if "name" not in data:
        return jsonify({"error": "name required"}), 400
    conn = _conn()
    try:
        uid = create_student(conn, data["name"])
        return jsonify({"id": uid}), 201
    finally:
        conn.close()


@bp.delete("/<int:sid>")
def remove_student(sid: int):
    conn = _conn()
    try:
        delete_student(conn, sid)
        return jsonify({"ok": True})
    finally:
        conn.close()
