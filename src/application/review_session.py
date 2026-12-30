from ..domain.article import Article, ArticleUrl
from .article_queue import ArticleQueue
from .article_selector import ArticleSelector
from .comment_review import CommentReview
from .ports import ArticleSite, CommentWriter, ReviewHistory, Reviewer

MAX_CANDIDATES = 5


class ReviewSession:
    """Main use case: review at most one article per run."""

    def __init__(self, site: ArticleSite, history: ReviewHistory,
                 writer: CommentWriter, reviewer: Reviewer):
        self._history = history
        self._reviewer = reviewer
        self._queue = ArticleQueue(history)
        self._selector = ArticleSelector(site, history, reviewer)
        self._comments = CommentReview(site, writer, reviewer)

    def run(self, urls: list[ArticleUrl]) -> None:
        pending = self._queue.pending(urls)
        if not pending:
            self._reviewer.show('Nenhum artigo novo encontrado.')
            return
        self._reviewer.show(f'{len(pending)} artigos encontrados.')
        article = self._selector.first_suitable(pending[:MAX_CANDIDATES])
        if not article:
            self._reviewer.show('Nenhum artigo adequado entre os candidatos analisados.')
            return
        self._review(article)

    def _review(self, article: Article) -> None:
        decision = self._comments.review(article)
        if decision.is_final:
            self._history.record(article.url, article.title, decision)
