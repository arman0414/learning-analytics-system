"""Domain models."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Student:
    id: int
    name: str


@dataclass
class ScoreRecord:
    student_id: int
    course_id: int
    week: int
    score: float
