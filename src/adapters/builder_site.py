from contextlib import contextmanager

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from ..domain.article import HOME, Article, ArticleUrl, InvalidArticleUrl
from ..domain.rejection import ArticleUnavailable
from .comment_section import CommentSection

ARTICLE_LINKS = 'a[href*="/content/"]'
READ_HREFS = '(links) => links.map(a => a.href)'
SIGNED_IN_MARK = 'header a[href="/notifications"]'
HOME_TIMEOUT = 60000
LOAD_TIMEOUT = 15000
SIGN_IN_TIMEOUT = 45000


class BuilderSite:
    """AWS Builder Center, driven through a Playwright page."""

    def __init__(self, page, editor_selector):
        self._page = page
        self._comments = CommentSection(page, editor_selector)

    def open_home(self):
        self._page.goto(HOME, wait_until='domcontentloaded', timeout=HOME_TIMEOUT)

    def is_signed_in(self):
        """Look for proof of a session: a slow page also counts as signed out."""
        try:
            self._page.locator(SIGNED_IN_MARK).first.wait_for(
                state='attached', timeout=SIGN_IN_TIMEOUT)
        except PlaywrightTimeoutError:
            return False
        return True

    def discover(self):
        links = self._page.locator(ARTICLE_LINKS)
        links.first.wait_for(timeout=LOAD_TIMEOUT)
        return _unique_articles(links.evaluate_all(READ_HREFS))

    def open(self, url):
        try:
            self._page.goto(str(url), wait_until='domcontentloaded')
            self._require_current(url)
            return Article(url, self._read(self._title()), self._read(self._body()))
        except PlaywrightTimeoutError as error:
            raise ArticleUnavailable('Tempo esgotado ao carregar o artigo.') from error

    def require_comments(self):
        self._comments.require_open()

    def show_title(self):
        self._title().scroll_into_view_if_needed()

    def fill_comment(self, text):
        self._comments.fill(text)

    def _require_current(self, url):
        try:
            current = ArticleUrl.parse(self._page.url)
        except InvalidArticleUrl as error:
            raise ArticleUnavailable('Navegação inválida.') from error
        if current.key != url.key:
            raise ArticleUnavailable('Redirecionamento inesperado.')

    def _title(self):
        return self._page.locator('h1').first

    def _body(self):
        article = self._page.locator('article').first
        return article if article.count() else self._page.locator('main').first

    @staticmethod
    def _read(locator):
        return locator.inner_text(timeout=LOAD_TIMEOUT).strip()


def _unique_articles(hrefs):
    found = {}
    for href in hrefs:
        try:
            url = ArticleUrl.parse(href)
        except InvalidArticleUrl:
            continue
        found.setdefault(url.key, url)
    return list(found.values())


@contextmanager
def open_builder_site(session_dir, editor_selector):
    """Open the home page in Chromium, reusing the persistent login session."""
    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            str(session_dir), headless=False)
        try:
            page = context.pages[0] if context.pages else context.new_page()
            site = BuilderSite(page, editor_selector)
            site.open_home()
            yield site
        finally:
            context.close()
