from ..domain.article import Article, ArticleUrl
from ..domain.rejection import ArticleRejected
from .ports import ArticleSite, ReviewHistory, Reviewer


class ArticleSelector:
    """Finds the first article open for comments, recording the rejected ones."""

    def __init__(self, site: ArticleSite, history: ReviewHistory, reviewer: Reviewer):
        self._site = site
        self._history = history
        self._reviewer = reviewer

    def first_suitable(self, urls: list[ArticleUrl]) -> Article | None:
        return next(filter(None, map(self._evaluate, urls)), None)

    def _evaluate(self, url: ArticleUrl) -> Article | None:
        self._reviewer.show(f'\nAnalisando: {url}')
        try:
            article = self._site.open(url)
        except ArticleRejected as rejection:
            return self._reject(url, str(url), rejection)
        self._reviewer.show(f'Artigo: {article.title}')
        try:
            self._site.require_comments()
        except ArticleRejected as rejection:
            return self._reject(url, article.title, rejection)
        return article

    def _reject(self, url: ArticleUrl, title: str, rejection: ArticleRejected) -> None:
        self._history.record(url, title, rejection.status)
        self._reviewer.acknowledge(rejection)
