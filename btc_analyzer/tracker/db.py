"""SQLite database for prediction tracking."""
import sqlite3
from datetime import datetime, timezone
from btc_analyzer.config import DB_PATH


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    _ensure_tables(conn)
    return conn


def _ensure_tables(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            btc_price_at_prediction REAL,
            pred_1h_direction TEXT,
            pred_1h_target REAL,
            pred_4h_direction TEXT,
            pred_4h_target REAL,
            pred_24h_direction TEXT,
            pred_24h_target REAL,
            confidence REAL,
            bull_target REAL,
            bear_target REAL,
            report_path TEXT
        );

        CREATE TABLE IF NOT EXISTS actuals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id INTEGER REFERENCES predictions(id),
            checked_at TEXT NOT NULL,
            window TEXT NOT NULL,
            actual_price REAL,
            direction_correct INTEGER,
            target_error_pct REAL
        );
    """)


def insert_prediction(pred: dict, report_path: str) -> int:
    """Insert a prediction record. Returns the prediction ID."""
    conn = _get_conn()
    cur = conn.execute(
        """INSERT INTO predictions
           (created_at, btc_price_at_prediction,
            pred_1h_direction, pred_1h_target,
            pred_4h_direction, pred_4h_target,
            pred_24h_direction, pred_24h_target,
            confidence, bull_target, bear_target, report_path)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.now(timezone.utc).isoformat(),
            pred.get("btc_price_at_prediction"),
            pred.get("pred_1h_direction"),
            pred.get("pred_1h_target"),
            pred.get("pred_4h_direction"),
            pred.get("pred_4h_target"),
            pred.get("pred_24h_direction"),
            pred.get("pred_24h_target"),
            pred.get("confidence"),
            pred.get("bull_target"),
            pred.get("bear_target"),
            report_path,
        ),
    )
    conn.commit()
    pred_id = cur.lastrowid
    conn.close()
    return pred_id


def insert_actual(prediction_id: int, window: str, actual_price: float,
                  direction_correct: bool, error_pct: float):
    """Insert an actual result for a prediction window."""
    conn = _get_conn()
    conn.execute(
        """INSERT INTO actuals
           (prediction_id, checked_at, window, actual_price,
            direction_correct, target_error_pct)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            prediction_id,
            datetime.now(timezone.utc).isoformat(),
            window,
            actual_price,
            1 if direction_correct else 0,
            error_pct,
        ),
    )
    conn.commit()
    conn.close()


def get_unchecked_predictions(window: str) -> list[dict]:
    """Get predictions that haven't been scored for a given window."""
    conn = _get_conn()
    rows = conn.execute(
        """SELECT p.* FROM predictions p
           WHERE p.id NOT IN (
               SELECT a.prediction_id FROM actuals a WHERE a.window = ?
           )
           ORDER BY p.created_at ASC""",
        (window,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_predictions(limit: int = 50) -> list[dict]:
    """Get recent predictions."""
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM predictions ORDER BY created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_accuracy_stats(days: int = 7) -> dict:
    """Get accuracy statistics for the past N days."""
    conn = _get_conn()
    rows = conn.execute(
        """SELECT a.window,
                  COUNT(*) as total,
                  SUM(a.direction_correct) as correct,
                  AVG(a.target_error_pct) as avg_error
           FROM actuals a
           JOIN predictions p ON a.prediction_id = p.id
           WHERE p.created_at >= datetime('now', ?)
           GROUP BY a.window""",
        (f"-{days} days",),
    ).fetchall()
    conn.close()

    stats = {}
    for row in rows:
        stats[row["window"]] = {
            "total": row["total"],
            "correct": row["correct"],
            "accuracy_pct": round(row["correct"] / row["total"] * 100, 1) if row["total"] > 0 else 0,
            "avg_error_pct": round(row["avg_error"], 2) if row["avg_error"] else 0,
        }
    return stats
