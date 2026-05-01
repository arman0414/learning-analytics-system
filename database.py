"""SQLite bootstrap + seed from CSV."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent


def get_db_path() -> Path:
    return Path(os.environ.get("LEARNING_DB_PATH", BASE_DIR / "learning.db"))


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL,
            title TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            week INTEGER NOT NULL,
            score REAL NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(course_id) REFERENCES courses(id)
        );

        CREATE UNIQUE INDEX IF NOT EXISTS ux_scores_student_course_week
        ON scores(student_id, course_id, week);
        """
    )
    conn.commit()


def seed_data(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT COUNT(*) c FROM students").fetchone()["c"]:
        return

    students_csv = BASE_DIR / "mock_data" / "students.csv"
    scores_csv = BASE_DIR / "mock_data" / "scores.csv"

    with students_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conn.execute(
                "INSERT INTO students (id, name) VALUES (?, ?)",
                (int(row["id"]), row["name"]),
            )

    # infer courses from scores file
    course_ids = set()
    with scores_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            course_ids.add(int(row["course_id"]))

    for cid in sorted(course_ids):
        conn.execute(
            "INSERT INTO courses (id, code, title) VALUES (?, ?, ?)",
            (cid, f"COURSE-{cid}", f"Course {cid}"),
        )

    with scores_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conn.execute(
                """
                INSERT OR REPLACE INTO scores (student_id, course_id, week, score)
                VALUES (?, ?, ?, ?)
                """,
                (
                    int(row["student_id"]),
                    int(row["course_id"]),
                    int(row["week"]),
                    float(row["score"]),
                ),
            )
    conn.commit()


def fetch_scores_for_student(conn: sqlite3.Connection, student_id: int) -> List[Dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT s.week, s.score, c.code as course_code, c.id as course_id
        FROM scores s
        JOIN courses c ON c.id = s.course_id
        WHERE s.student_id = ?
        ORDER BY s.week, c.id
        """,
        (student_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def fetch_all_scores(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT student_id, course_id, week, score
        FROM scores
        """
    ).fetchall()
    return [dict(r) for r in rows]


def insert_score(conn: sqlite3.Connection, payload: Dict[str, Any]) -> None:
    conn.execute(
        """
        INSERT INTO scores (student_id, course_id, week, score)
        VALUES (:student_id, :course_id, :week, :score)
        ON CONFLICT(student_id, course_id, week)
        DO UPDATE SET score = excluded.score
        """,
        payload,
    )
    conn.commit()


def list_students(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT id, name FROM students ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def get_student(conn: sqlite3.Connection, sid: int) -> Dict[str, Any] | None:
    row = conn.execute("SELECT id, name FROM students WHERE id = ?", (sid,)).fetchone()
    return dict(row) if row else None


def create_student(conn: sqlite3.Connection, name: str) -> int:
    cur = conn.execute("INSERT INTO students (name) VALUES (?)", (name,))
    conn.commit()
    return int(cur.lastrowid)


def delete_student(conn: sqlite3.Connection, sid: int) -> None:
    conn.execute("DELETE FROM scores WHERE student_id = ?", (sid,))
    conn.execute("DELETE FROM students WHERE id = ?", (sid,))
    conn.commit()
