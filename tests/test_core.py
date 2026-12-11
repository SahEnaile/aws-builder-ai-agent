import pytest
from src.browser import article_url
from src.database import History
from src.agent import make_prompt

@pytest.mark.parametrize('href,expected', [
    ('/content/abc123/title?x=1','https://builder.aws.com/content/abc123/title'),
    ('https://builder.aws.com/content/abc123','https://builder.aws.com/content/abc123'),
    ('https://example.org/content/abc123',None),
    ('/content/',None),
    ('/start',None),
    ('http://builder.aws.com/content/abc123',None),
    ('https://builder.aws.com.evil.org/content/abc123',None),
])
def test_url(href, expected):
    assert article_url(href) == expected

def test_history(tmp_path):
    p = tmp_path / 'history.sqlite3'
    h = History(p)
    assert not h.contains('u')
    h.save('u','Title','reviewed')
    assert History(p).contains('u')

def test_invalid_status(tmp_path):
    with pytest.raises(ValueError):
        History(tmp_path/'db').save('u','t','posted')

def test_prompt():
    p = make_prompt('AWS', 'Bedrock supports models')
    assert 'Bedrock supports models' in p and 'human to review' in p

def test_prompt_limit():
    assert 'x'*18001 not in make_prompt('test','x'*20000)


def test_article_key():
    from src.browser import article_key
    assert article_key('https://builder.aws.com/content/abc123/title') == 'https://builder.aws.com/content/abc123'

def test_ollama_service_url(monkeypatch):
    import json
    import io
    from src import agent
    monkeypatch.setenv('OLLAMA_URL', 'http://ollama:11434/')
    def fake_open(request, timeout):
        assert request.full_url == 'http://ollama:11434/api/generate'
        assert json.loads(request.data)['model']
        return io.BytesIO(b'{"response":"A relevant draft."}')
    monkeypatch.setattr(agent, 'urlopen', fake_open)
    assert agent.draft_comment('title','body') == 'A relevant draft.'
