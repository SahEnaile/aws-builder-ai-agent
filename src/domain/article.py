from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit, urlunsplit

from .rejection import ArticleUnavailable

HOME = 'https://builder.aws.com/'
HOST = 'builder.aws.com'
MIN_BODY_LENGTH = 300
PREVIEW_LENGTH = 180


class InvalidArticleUrl(ValueError):
    """The address does not point to an AWS Builder Center article."""


@dataclass(frozen=True)
class ArticleUrl:
    value: str

    @classmethod
    def parse(cls, href):
        parts = urlsplit(urljoin(HOME, href))
        if (parts.scheme, parts.netloc) != ('https', HOST):
            raise InvalidArticleUrl(href)
        section, _, slug = parts.path.lstrip('/').partition('/')
        if section != 'content' or not slug.split('/')[0].isalnum():
            raise InvalidArticleUrl(href)
        return cls(urlunsplit(('https', HOST, parts.path.rstrip('/'), '', '')))

    @property
    def key(self):
        """Identify the article by its ID, ignoring the title slug."""
        article_id = urlsplit(self.value).path.split('/')[2]
        return f'{HOME}content/{article_id}'

    def __str__(self):
        return self.value


@dataclass(frozen=True)
class Article:
    url: ArticleUrl
    title: str
    body: str

    def __post_init__(self):
        if len(self.body) < MIN_BODY_LENGTH:
            raise ArticleUnavailable('Texto do artigo ausente ou curto demais.')

    @property
    def preview(self):
        return ' '.join(self.body.split())[:PREVIEW_LENGTH]
