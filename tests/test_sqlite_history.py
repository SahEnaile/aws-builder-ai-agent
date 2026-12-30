import pytest

from src.adapters.sqlite_history import SqliteHistory
from src.domain.article import ArticleUrl
from src.domain.review import ReviewStatus

URL = ArticleUrl.parse('/content/abc123/title')


def test_history_persists_between_instances(tmp_path):
    path = tmp_path / 'history.sqlite3'
    history = SqliteHistory(path)
    assert history.find(URL).status is ReviewStatus.PENDING
    history.record(URL, 'Title', ReviewStatus.REVIEWED)
    assert SqliteHistory(path).find(URL).status is ReviewStatus.REVIEWED


def test_history_refuses_pending_status(tmp_path):
    with pytest.raises(ValueError):
        SqliteHistory(tmp_path / 'db').record(URL, 'Title', ReviewStatus.PENDING)
