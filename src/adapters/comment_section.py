import re

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ..application.ports import CommentNotInserted
from ..domain.rejection import ArticleUnavailable, CommentsDisabled

HEADING = re.compile(r'^(Comentários|Comments)\s*(\(\d+\))?$', re.IGNORECASE)
DISABLED_WARNING = re.compile(
    r'Os comentários não estão disponíveis neste artigo'
    r'|Comments (?:are )?not available (?:on|for|in) this article'
    r'|Comments (?:are )?disabled (?:on|for|in) this article',
    re.IGNORECASE,
)
# Slate renders its placeholder as text inside the editor, so it must be ignored.
READ_EDITOR_TEXT = '''(editor) => {
    const copy = editor.cloneNode(true);
    copy.querySelectorAll('[data-slate-placeholder]').forEach(node => node.remove());
    return (editor.value ?? copy.textContent).trim();
}'''


class CommentSection:
    """The comments area of the article currently open."""

    def __init__(self, page, editor_selector):
        self._page = page
        self._editors = page.locator(editor_selector).filter(visible=True)
        self._warning = page.get_by_text(DISABLED_WARNING).filter(visible=True)

    def require_open(self):
        self._scroll_into_view()
        self._wait_until_loaded()
        if self._warning.count():
            raise CommentsDisabled('Comentários indisponíveis neste artigo.')
        if not self._has_single_editor() or not self._editors.first.is_editable():
            raise ArticleUnavailable('Editor de comentários não identificado.')

    def fill(self, text):
        if not self._has_single_editor():
            raise CommentNotInserted('editor não identificado de forma única.')
        editor = self._editors.first
        if not editor.is_editable():
            raise CommentNotInserted('o editor não é editável.')
        editor.scroll_into_view_if_needed()
        if editor.evaluate(READ_EDITOR_TEXT):
            raise CommentNotInserted('o editor já contém texto.')
        editor.fill(text)

    def _has_single_editor(self):
        return self._editors.count() == 1

    def _scroll_into_view(self):
        """Trigger lazy loading; pages without the heading are still checked."""
        try:
            self._page.get_by_text(HEADING).first.scroll_into_view_if_needed(timeout=5000)
        except PlaywrightTimeoutError:
            pass

    def _wait_until_loaded(self):
        try:
            self._warning.or_(self._editors).first.wait_for(state='visible', timeout=10000)
        except PlaywrightTimeoutError as error:
            raise ArticleUnavailable(
                'Não foi possível identificar o estado dos comentários.') from error
