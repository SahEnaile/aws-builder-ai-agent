import sqlite3
from pathlib import Path

from ..domain.review import ReviewRecord, ReviewStatus

CREATE_TABLE = '''
    CREATE TABLE IF NOT EXISTS articles (
        url TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        status TEXT NOT NULL,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
'''
FIND = 'SELECT status, updated_at FROM articles WHERE url = ?'
UPSERT = '''
    INSERT INTO articles (url, title, status) VALUES (?, ?, ?)
    ON CONFLICT (url) DO UPDATE SET
        title = excluded.title,
        status = excluded.status,
        updated_at = CURRENT_TIMESTAMP
'''


class SqliteHistory:
    def __init__(self, path):
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute(CREATE_TABLE)

    def find(self, url):
        with self._connect() as db:
            row = db.execute(FIND, (url.key,)).fetchone()
        if row is None:
            return ReviewRecord()
        status, updated_at = row
        return ReviewRecord(ReviewStatus(status), updated_at)

    def record(self, url, title, status):
        if status is ReviewStatus.PENDING:
            raise ValueError('Pending articles are not recorded')
        with self._connect() as db:
            db.execute(UPSERT, (url.key, title, status.value))

    def _connect(self):
        return sqlite3.connect(self._path)
