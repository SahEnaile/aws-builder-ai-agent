"""What the use cases need from the outside world."""
from typing import Protocol

from ..domain.article import Article, ArticleUrl
from ..domain.rejection import ArticleRejected
from ..domain.review import ReviewRecord, ReviewStatus


class CommentNotInserted(Exception):
    """The comment editor cannot be filled safely."""


class DraftFailed(Exception):
    """The comment draft could not be generated."""


class SignInSite(Protocol):
    def open_home(self) -> None: ...

    def is_signed_in(self) -> bool: ...


class ArticleSite(Protocol):
    def open(self, url: ArticleUrl) -> Article:
        """Raise ArticleRejected when the article cannot be read."""

    def require_comments(self) -> None:
        """Raise ArticleRejected when the open article cannot be commented on."""

    def show_title(self) -> None: ...

    def fill_comment(self, text: str) -> None:
        """Raise CommentNotInserted when the editor cannot be filled safely."""


class ReviewHistory(Protocol):
    def find(self, url: ArticleUrl) -> ReviewRecord: ...

    def record(self, url: ArticleUrl, title: str, status: ReviewStatus) -> None: ...


class CommentWriter(Protocol):
    def write(self, article: Article) -> str:
        """Raise DraftFailed when no usable draft can be generated."""


class Reviewer(Protocol):
    """The person in charge: sees progress and makes every decision."""

    def show(self, message: str) -> None: ...

    def pause(self, message: str) -> None: ...

    def acknowledge(self, rejection: ArticleRejected) -> None: ...

    def confirms_sign_in(self) -> bool:
        """Ask the person to sign in. False means they gave up."""

    def approves(self, article: Article) -> bool: ...

    def decide(self) -> ReviewStatus: ...
