"""Composition root: reads the command line and wires the adapters."""
import argparse

from .adapters.builder_site import open_builder_site
from .adapters.desktop_reviewer import DesktopReviewer, InspectingReviewer
from .adapters.ollama_writer import OllamaWriter
from .adapters.sqlite_history import SqliteHistory
from .application.review_session import ReviewSession
from .application.sign_in_guard import SignInGuard
from .domain.article import ArticleUrl, InvalidArticleUrl
from .settings import HISTORY_PATH, SESSION_DIR, Settings


def login(settings):
    with open_builder_site(SESSION_DIR, settings.comment_selector):
        input('Faça login e pressione Enter quando terminar: ')


def review_discovered(settings):
    with open_builder_site(SESSION_DIR, settings.comment_selector) as site:
        reviewer = DesktopReviewer()
        if SignInGuard(site, reviewer).ensure():
            _session(site, settings, reviewer).run(site.discover())


def review_single(settings, url):
    with open_builder_site(SESSION_DIR, settings.comment_selector) as site:
        reviewer = InspectingReviewer()
        if SignInGuard(site, reviewer).ensure():
            _session(site, settings, reviewer).run([url])


def _session(site, settings, reviewer):
    writer = OllamaWriter(settings.ollama_url, settings.ollama_model)
    return ReviewSession(site, SqliteHistory(HISTORY_PATH), writer, reviewer)


def _article_url(text):
    try:
        return ArticleUrl.parse(text)
    except InvalidArticleUrl as error:
        raise argparse.ArgumentTypeError(
            'deve ser um artigo de https://builder.aws.com/content/') from error


def _parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument('--login', action='store_true', help='authenticate manually')
    parser.add_argument('--url', type=_article_url, help='review a specific article')
    return parser.parse_args()


def main():
    arguments = _parse_arguments()
    settings = Settings.from_env()
    if arguments.login:
        return login(settings)
    if arguments.url:
        return review_single(settings, arguments.url)
    return review_discovered(settings)


if __name__ == '__main__':
    main()
