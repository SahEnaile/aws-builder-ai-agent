import sqlite3
from pathlib import Path

class History:
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS articles (url TEXT PRIMARY KEY, title TEXT NOT NULL, status TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)')

    def contains(self, url):
        with sqlite3.connect(self.path) as db:
            return db.execute('SELECT 1 FROM articles WHERE url = ?', (url,)).fetchone() is not None

    def save(self, url, title, status):
        if status not in {'reviewed', 'skipped'}:
            raise ValueError('Invalid status')
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT INTO articles(url,title,status) VALUES(?,?,?) ON CONFLICT(url) DO UPDATE SET title=excluded.title,status=excluded.status,updated_at=CURRENT_TIMESTAMP', (url,title,status))
