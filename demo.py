"""Build a demo database or open an existing one and print both results."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from club import conflicts, event, result, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, help="Create this file if it is absent")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    create = args.db is None or not args.db.exists()
    with closing(sqlite3.connect(args.db or ":memory:")) as db:
        db.execute("PRAGMA foreign_keys = ON")
        if create:
            for name in ("schema.sql", "demo.sql"):
                db.executescript((root / "sql" / name).read_text(encoding="utf-8"))
        schedule = [event(*row) for row in db.execute(
            "SELECT id, team_id, starts_at, ends_at FROM event WHERE team_id = ?", (1,))]
        results = [result(*row) for row in db.execute(
            "SELECT event_id, team_id, scored, conceded FROM results WHERE team_id = ?", (1,))]
        candidate = event("NEW", 1, "2026-11-25T18:30", "2026-11-25T20:30")
        print("Conflicts:", ", ".join(conflicts(schedule, candidate)))
        print("Played, won, drawn, lost, scored, conceded:", *summary(results, 1))
        print("SQLite:", sqlite3.sqlite_version)
        print("Database integrity:", db.execute("PRAGMA integrity_check").fetchone()[0])
        print("Foreign key violations:", len(db.execute("PRAGMA foreign_key_check").fetchall()))


if __name__ == "__main__":
    main()

