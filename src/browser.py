import os
from urllib.parse import urlsplit, urljoin, urlunsplit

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
    # Override after inspecting the authenticated UI if necessary.
    selector = os.getenv('COMMENT_SELECTOR', 'textarea[placeholder*="comment" i], [contenteditable="true"][aria-label*="comment" i], [contenteditable="true"][data-placeholder*="comment" i]')
    candidates = page.locator(selector).filter(visible=True)
    if candidates.count() != 1:
        raise RuntimeError('Comment editor not uniquely identified. Set COMMENT_SELECTOR after inspecting the page.')
    editor = candidates.first
    editor.scroll_into_view_if_needed()
    if editor.evaluate('(el) => (el.value ?? el.innerText ?? "").trim()'):
        raise RuntimeError('Editor already contains text; refusing to overwrite it.')
    editor.fill(text)
