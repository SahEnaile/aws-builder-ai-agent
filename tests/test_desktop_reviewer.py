import pytest

pytest.importorskip('PySide6.QtWidgets')

from src.adapters import desktop_reviewer
from src.adapters.desktop_reviewer import DesktopReviewer
from src.domain.article import Article, ArticleUrl
from src.domain.review import ReviewStatus

ARTICLE = Article(ArticleUrl.parse('/content/abc123/title'), 'Title', 'x' * 300)


@pytest.mark.parametrize('label,expected', [
    ('Já publiquei', ReviewStatus.REVIEWED),
    ('Ignorar', ReviewStatus.SKIPPED),
    ('Depois', ReviewStatus.PENDING),
    (None, ReviewStatus.PENDING),
])
def test_decision(monkeypatch, label, expected):
    monkeypatch.setattr(desktop_reviewer, 'ask', _answer(label))
    assert DesktopReviewer().decide() is expected


@pytest.mark.parametrize('label,expected', [
    ('Aprovar artigo', True), ('Agora não', False), (None, False)])
def test_approval(monkeypatch, label, expected):
    monkeypatch.setattr(desktop_reviewer, 'ask', _answer(label))
    assert DesktopReviewer().approves(ARTICLE) is expected


def _answer(label):
    """Simulate clicking the button with this label; None dismisses the window."""
    def ask(message, choices):
        return next((choice.value for choice in choices if choice.label == label), None)
    return ask
