import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SESSION_DIR = ROOT / '.browser-session'
HISTORY_PATH = ROOT / 'data' / 'history.sqlite3'
DEFAULT_COMMENT_SELECTOR = '#comments [role="textbox"][contenteditable="true"]'


@dataclass(frozen=True)
class Settings:
    ollama_url: str
    ollama_model: str
    comment_selector: str

    @classmethod
    def from_env(cls):
        return cls(
            ollama_url=os.getenv('OLLAMA_URL') or 'http://127.0.0.1:11434',
            ollama_model=os.getenv('OLLAMA_MODEL') or 'qwen2.5:3b',
            comment_selector=os.getenv('COMMENT_SELECTOR') or DEFAULT_COMMENT_SELECTOR,
        )
