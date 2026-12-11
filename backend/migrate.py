"""Migraciones SQL ordenadas, con historial y exclusión mutua."""
from pathlib import Path

MIGRATIONS = Path(__file__).with_name("migrations")


def upgrade(db):
    applied = []
    with db.transaction():
        db.execute("SELECT pg_advisory_xact_lock(704218530)")
        db.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
        for migration in sorted(MIGRATIONS.glob("*.sql")):
            version = migration.stem
            if db.execute("SELECT 1 FROM schema_migrations WHERE version = %s", (version,)).fetchone():
                continue
            db.execute(migration.read_text(encoding="utf-8"))
            db.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (version,))
            applied.append(version)
    return applied
