# Personalized Learning Analytics System

Flask API + Chart.js dashboard for class-level analytics, per-student trends, and rule-based study recommendations.

## Database schema (ASCII)

```
students (id PK, name)
    │
    └──< scores (id PK, student_id FK, course_id FK, week, score) >──┐
                                                                      │
courses (id PK, code, title) ─────────────────────────────────────────┘
UNIQUE(student_id, course_id, week)
```

## API

| Method | Path | Body / params | Description |
|--------|------|---------------|-------------|
| GET | `/api/students` | | List students |
| GET | `/api/students/<id>` | | Student detail |
| POST | `/api/students` | `{name}` | Create student |
| DELETE | `/api/students/<id>` | | Delete student + scores |
| POST | `/api/performance` | `{student_id,course_id,score,week}` | Upsert score |
| GET | `/api/performance/<id>` | | Scores + analytics + percentile |
| GET | `/api/recommendations?student_id=` | | Rule-based tips |
| GET | `/api/dashboard` | | Class aggregates, top 5, at-risk |

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_mock_csv.py   # regenerates CSVs if needed
python app.py
```

Open `http://127.0.0.1:5050/`.

## Recommendation engine

- Latest score `< 50` → **Focus review** + static resource URL.
- `50–70` → **Practice problems**.
- `> 70` → **Advance to next topic**.
- Declining pattern in last four weeks for a course → **Schedule tutoring session** (heuristic).

## Tests

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Future ML upgrade path

- Replace hand-tuned thresholds with gradient-boosted models on historical outcomes.
- Sequence models (LSTM/Transformer) on weekly score tensors for early dropout risk.
