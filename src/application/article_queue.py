from ..domain.article import ArticleUrl
from .ports import ReviewHistory


class ArticleQueue:
    """Orders unfinished articles: new ones first, then the oldest failures."""

    def __init__(self, history: ReviewHistory):
        self._history = history

    def pending(self, urls: list[ArticleUrl]) -> list[ArticleUrl]:
        records = {url: self._history.find(url) for url in urls}
        unfinished = [url for url in urls if not records[url].status.is_final]
        return sorted(unfinished, key=lambda url: records[url].updated_at)
