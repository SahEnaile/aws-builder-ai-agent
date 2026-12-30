from ..domain.article import Article
from ..domain.rejection import ArticleRejected
from ..domain.review import ReviewStatus
from .ports import ArticleSite, CommentNotInserted, CommentWriter, DraftFailed, Reviewer


class CommentReview:
    """Drafts a comment for an approved article. Publishing is always manual."""

    def __init__(self, site: ArticleSite, writer: CommentWriter, reviewer: Reviewer):
        self._site = site
        self._writer = writer
        self._reviewer = reviewer

    def review(self, article: Article) -> ReviewStatus:
        self._site.show_title()
        if not self._reviewer.approves(article):
            self._reviewer.show('Artigo adiado.')
            return ReviewStatus.PENDING
        try:
            draft = self._draft(article)
        except DraftFailed as error:
            self._reviewer.pause(f'Rascunho não gerado: {error}')
            return ReviewStatus.PENDING
        return self._insert(draft)

    def _draft(self, article: Article) -> str:
        self._reviewer.show('Artigo aprovado. Gerando rascunho...')
        draft = self._writer.write(article)
        self._reviewer.show(f'\nRascunho:\n{draft}\n')
        return draft

    def _insert(self, draft: str) -> ReviewStatus:
        try:
            self._site.require_comments()
            self._site.fill_comment(draft)
        except ArticleRejected:
            self._reviewer.show('Editor indisponível. Nenhuma interação realizada.')
            return ReviewStatus.PENDING
        except CommentNotInserted as error:
            self._reviewer.pause(f'Editor não preenchido: {error}')
            return ReviewStatus.PENDING
        self._reviewer.show('Rascunho inserido. Revise e publique manualmente.')
        return self._reviewer.decide()
