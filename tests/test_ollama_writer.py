import io
import json
from urllib.error import HTTPError, URLError

import pytest

from src.adapters import ollama_writer
from src.adapters.ollama_writer import OllamaWriter, build_prompt
from src.application.ports import DraftFailed
from src.domain.article import Article, ArticleUrl

URL = ArticleUrl.parse('/content/abc123/title')


def test_prompt_contains_article_and_human_review():
    prompt = build_prompt(Article(URL, 'AWS', 'Bedrock supports models. ' * 20))
    assert 'Bedrock supports models' in prompt
    assert 'human to review' in prompt


def test_prompt_limits_article_length():
    assert 'x' * 18001 not in build_prompt(Article(URL, 'Title', 'x' * 20000))


def test_writer_calls_configured_service(monkeypatch):
    def fake_open(request, timeout):
        assert request.full_url == 'http://ollama:11434/api/generate'
        assert json.loads(request.data)['model'] == 'qwen'
        return io.BytesIO(b'{"response":"A relevant draft."}')

    monkeypatch.setattr(ollama_writer, 'urlopen', fake_open)
    writer = OllamaWriter('http://ollama:11434/', 'qwen')
    assert writer.write(Article(URL, 'Title', 'x' * 300)) == 'A relevant draft.'


@pytest.mark.parametrize('error,message', [
    (HTTPError('url', 404, 'Not Found', None, None), 'ollama pull qwen'),
    (HTTPError('url', 500, 'Server Error', None, None), 'HTTP 500'),
    (TimeoutError(), 'não respondeu'),
    (URLError('refused'), 'conectar'),
])
def test_writer_explains_service_failures(monkeypatch, error, message):
    def failing_open(request, timeout):
        raise error

    monkeypatch.setattr(ollama_writer, 'urlopen', failing_open)
    with pytest.raises(DraftFailed, match=message):
        OllamaWriter('http://ollama', 'qwen').write(Article(URL, 'Title', 'x' * 300))


@pytest.mark.parametrize('body', [
    b'not json', b'{}', b'{"response":" "}', json.dumps({'response': 'x' * 1501}).encode()])
def test_writer_rejects_unusable_responses(monkeypatch, body):
    monkeypatch.setattr(ollama_writer, 'urlopen', lambda request, timeout: io.BytesIO(body))
    with pytest.raises(DraftFailed):
        OllamaWriter('http://ollama', 'qwen').write(Article(URL, 'Title', 'x' * 300))
