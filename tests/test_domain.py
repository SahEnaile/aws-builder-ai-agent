import pytest

from src.domain.article import Article, ArticleUrl, InvalidArticleUrl
from src.domain.rejection import ArticleUnavailable

ARTICLE = 'https://builder.aws.com/content/abc123'


@pytest.mark.parametrize('href,expected', [
    ('/content/abc123/title?x=1', f'{ARTICLE}/title'),
    (ARTICLE, ARTICLE),
])
def test_article_url_is_canonical(href, expected):
    assert str(ArticleUrl.parse(href)) == expected


@pytest.mark.parametrize('href', [
    'https://example.org/content/abc123',
    '/content/',
    '/start',
    'http://builder.aws.com/content/abc123',
    'https://builder.aws.com.evil.org/content/abc123',
])
def test_other_urls_are_invalid(href):
    with pytest.raises(InvalidArticleUrl):
        ArticleUrl.parse(href)


def test_key_ignores_title_slug():
    assert ArticleUrl.parse(f'{ARTICLE}/title').key == ARTICLE


def test_short_article_is_unavailable():
    with pytest.raises(ArticleUnavailable):
        Article(ArticleUrl.parse(ARTICLE), 'Title', 'too short')
