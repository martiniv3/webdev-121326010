"""Small DB adapter: SQLite locally, PostgreSQL on Render/Neon."""
import os, sqlite3, threading
from pathlib import Path
from contextlib import contextmanager
ROOT = Path(__file__).resolve().parents[1]

class Database:

    def __init__(self, url):
        self.url = url
        self.pg = url.startswith(('postgres://', 'postgresql://'))
        self.lock = threading.RLock()

    @contextmanager
    def transaction(self):
        with self.lock:
            if self.pg:
                import psycopg
                from psycopg.rows import dict_row
                conn = psycopg.connect(self.url, row_factory=dict_row)
            else:
                conn = sqlite3.connect(self.url, timeout=15)
                conn.row_factory = sqlite3.Row
                conn.execute('PRAGMA foreign_keys=ON')
            try:
                # SQLite serializes writes; PostgreSQL locks individual rows in the repository.
                if not self.pg:
                    conn.execute('BEGIN IMMEDIATE')
                yield Query(conn, self.pg)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def migrate(self):
        with self.transaction() as q:
            if self.pg:
                q.run('SELECT pg_advisory_xact_lock(613782)')
            q.run('CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY)')
            done = {r['version'] for r in q.all('SELECT version FROM schema_migrations')}
            for file in sorted((ROOT / 'migrations').glob('*.sql')):
                if file.name not in done:
                    for statement in file.read_text().split(';'):
                        if statement.strip():
                            q.run(statement)
                    q.run('INSERT INTO schema_migrations VALUES (?)', (file.name,))

class Query:

    def __init__(self, conn, pg):
        self.conn, self.pg = (conn, pg)

    def run(self, sql, args=()):
        return self.conn.execute(sql.replace('?', '%s') if self.pg else sql, args)

    def all(self, sql, args=()):
        return [dict(r) for r in self.run(sql, args).fetchall()]

    def one(self, sql, args=()):
        row = self.run(sql, args).fetchone()
        return dict(row) if row else None

    def locked(self, sql, args=()):
        return self.one(sql + (' FOR UPDATE' if self.pg else ''), args)
