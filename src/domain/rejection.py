"""Reasons to leave an article aside. Each one knows how it is recorded."""
from .review import ReviewStatus


class ArticleRejected(Exception):
    status = ReviewStatus.FAILED


class ArticleUnavailable(ArticleRejected):
    """The article cannot be processed now, but may work later."""


class CommentsDisabled(ArticleRejected):
    """The article does not accept comments."""

    status = ReviewStatus.SKIPPED
