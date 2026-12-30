import pytest

from src.adapters.sqlite_history import SqliteHistory
from src.application.ports import CommentNotInserted, DraftFailed
from src.application.review_session import MAX_CANDIDATES, ReviewSession
from src.domain.article import Article, ArticleUrl
from src.domain.rejection import ArticleUnavailable, CommentsDisabled
from src.domain.review import ReviewStatus

GOOD = ArticleUrl.parse('/content/good/title')
BAD = ArticleUrl.parse('/content/bad/title')


class FakeSite:
    def __init__(self, unreadable=(), closed=None, editor_error=None):
        self.unreadable = unreadable
        self.closed = closed or {}
        self.editor_error = editor_error
        self.opened = []
        self.comment = None

    def open(self, url):
        self.opened.append(url)
        if url in self.unreadable:
            raise ArticleUnavailable('unreadable')
        return Article(url, 'Title', 'x' * 300)

    def require_comments(self):
        if self.opened[-1] in self.closed:
            raise self.closed[self.opened[-1]]

    def show_title(self):
        pass

    def fill_comment(self, text):
        if self.editor_error:
            raise self.editor_error
        self.comment = text


class FakeWriter:
    def __init__(self, error=None):
        self.error = error

    def write(self, article):
        if self.error:
            raise self.error
        return 'draft'


class FakeReviewer:
    def __init__(self, approval=True, decision=ReviewStatus.REVIEWED):
        self.approval = approval
        self.decision = decision
        self.rejections = []

    def show(self, message):
        pass

    pause = show

    def acknowledge(self, rejection):
        self.rejections.append(rejection)

    def approves(self, article):
        return self.approval

    def decide(self):
        return self.decision


@pytest.fixture
def history(tmp_path):
    return SqliteHistory(tmp_path / 'history.sqlite3')


def run(site, history, urls, reviewer=None, writer=None):
    ReviewSession(site, history, writer or FakeWriter(), reviewer or FakeReviewer()).run(urls)


@pytest.mark.parametrize('site,recorded', [
    (FakeSite(unreadable=[BAD]), ReviewStatus.FAILED),
    (FakeSite(closed={BAD: ArticleUnavailable('unknown')}), ReviewStatus.FAILED),
    (FakeSite(closed={BAD: CommentsDisabled('disabled')}), ReviewStatus.SKIPPED),
])
def test_rejected_article_does_not_block_queue(history, site, recorded):
    reviewer = FakeReviewer()
    run(site, history, [BAD, GOOD], reviewer)
    assert site.comment == 'draft'
    assert len(reviewer.rejections) == 1
    assert history.find(BAD).status is recorded
    assert history.find(GOOD).status is ReviewStatus.REVIEWED


def test_failures_are_retried_after_new_articles(history):
    failing = [ArticleUrl.parse(f'/content/bad{i}/title') for i in range(MAX_CANDIDATES)]
    urls = [*failing, GOOD]
    attempts = []
    for _ in range(3):
        site = FakeSite(unreadable=failing)
        run(site, history, urls)
        attempts.append(site.opened)
    assert attempts == [failing, [GOOD], failing]


@pytest.mark.parametrize('site,reviewer', [
    (FakeSite(), FakeReviewer(approval=False)),
    (FakeSite(), FakeReviewer(decision=ReviewStatus.PENDING)),
    (FakeSite(editor_error=CommentNotInserted('busy')), FakeReviewer()),
])
def test_undecided_article_stays_pending(history, site, reviewer):
    run(site, history, [GOOD], reviewer)
    assert history.find(GOOD).status is ReviewStatus.PENDING


def test_draft_failure_leaves_article_pending_and_editor_untouched(history):
    site = FakeSite()
    run(site, history, [GOOD], writer=FakeWriter(DraftFailed('offline')))
    assert site.comment is None
    assert history.find(GOOD).status is ReviewStatus.PENDING
