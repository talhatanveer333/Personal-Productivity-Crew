import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config.settings import DB_PATH, SCREENSHOTS_DIR, RETENTION_DAYS


@contextmanager
def get_connection():
    """Yield a transactional SQLite connection; commits on success, rolls back on error."""
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create all tables and indexes from schema.sql if they don't exist."""
    schema = (Path(__file__).parent / "schema.sql").read_text()
    with get_connection() as conn:
        conn.executescript(schema)


def execute(query: str, params: tuple = ()):
    """Run a single write query (INSERT / UPDATE / DELETE)."""
    with get_connection() as conn:
        return conn.execute(query, params)


def fetchall(query: str, params: tuple = ()) -> list:
    """Return all rows for a SELECT query."""
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def fetchone(query: str, params: tuple = ()):
    """Return the first row for a SELECT query."""
    with get_connection() as conn:
        return conn.execute(query, params).fetchone()


def cleanup_old_data(retention_days: int = RETENTION_DAYS):
    """
    Delete DB rows and screenshot files older than retention_days.
    Runs inside a single transaction.
    """
    cutoff = f"datetime('now', 'localtime', '-{retention_days} days')"

    with get_connection() as conn:
        # Collect screenshot filepaths before deleting rows
        old_shots = conn.execute(
            f"SELECT filepath FROM screenshots WHERE created_at < {cutoff}"
        ).fetchall()

        conn.execute(f"DELETE FROM screenshots   WHERE created_at  < {cutoff}")
        conn.execute(f"DELETE FROM activity_logs WHERE timestamp   < {cutoff}")
        conn.execute(f"DELETE FROM idle_periods  WHERE start_time  < {cutoff}")
        conn.execute(f"DELETE FROM mood_logs     WHERE timestamp   < {cutoff}")

    # Remove stale image files outside the transaction
    for row in old_shots:
        p = Path(row["filepath"])
        if p.exists():
            p.unlink()
