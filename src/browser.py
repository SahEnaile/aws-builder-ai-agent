import os
from urllib.parse import urlsplit, urljoin, urlunsplit
import re
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

HOME = 'https://builder.aws.com/'


def article_url(href):
    parts = urlsplit(urljoin(HOME, href))
    if parts.scheme != 'https' or parts.netloc != 'builder.aws.com':
        return None
    path = parts.path.split('/')
    if len(path) < 3 or path[1] != 'content' or not path[2].isalnum():
        return None
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip('/'), '', ''))


def article_key(url):
    return HOME + 'content/' + urlsplit(url).path.split('/')[2]


def discover(page):
    hrefs = page.locator('a[href*="/content/"]').evaluate_all('(links) => links.map(a => a.href)')
    found = {}
    for href in hrefs:
        if url := article_url(href):
            found.setdefault(article_key(url), url)
    return list(found.values())


def extract(page):
    title = page.locator('h1').first.inner_text(timeout=15000).strip()
    body = page.locator('article').first
    if not body.count():
        body = page.locator('main').first
    text = body.inner_text(timeout=15000).strip()
    if len(text) < 300:
        raise RuntimeError('Article text not available or too short')
    return title, text



def fill_editor(page, text):

    candidates = comment_editors(page)

    if candidates.count() != 1:
        raise RuntimeError(
            "Comment editor not uniquely identified."
        )

    editor = candidates.first

    if not editor.is_editable():
        raise RuntimeError(
            "Comment editor is not editable."
        )

    editor.scroll_into_view_if_needed()

    if editor.evaluate(
        '(el) => (el.value ?? el.innerText ?? "").trim()'
    ):
        raise RuntimeError(
            "Editor already contains text."
        )

    editor.fill(text)

DISABLED_COMMENTS_RE = re.compile(
    r"Os comentários não estão disponíveis neste artigo"
    r"|Comments (?:are )?not available (?:on|for|in) this article"
    r"|Comments (?:are )?disabled (?:on|for|in) this article",
    re.IGNORECASE
)


def comment_editors(page):

    selector = os.getenv(
        "COMMENT_SELECTOR",
        'textarea[placeholder*="comment" i], '
        '[contenteditable="true"][aria-label*="comment" i], '
        '[contenteditable="true"][data-placeholder*="comment" i]'
    )

    return page.locator(selector).filter(visible=True)


def comments_status(page):

    heading = page.get_by_text(
        re.compile(
            r"^(Comentários|Comments)\s*(\(\d+\))?$",
            re.IGNORECASE
        )
    ).first

    try:
        heading.scroll_into_view_if_needed(timeout=5000)

    except PlaywrightTimeoutError:
        pass

    warning = page.get_by_text(
        DISABLED_COMMENTS_RE
    ).filter(visible=True)

    editors = comment_editors(page)

    try:
        warning.or_(editors).first.wait_for(
            state="visible",
            timeout=10000
        )

    except PlaywrightTimeoutError:
        return "unknown"

    if warning.count() > 0:
        return "disabled"

    if editors.count() == 1 and editors.first.is_editable():
        return "available"

    return "unknown"
