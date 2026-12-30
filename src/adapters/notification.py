"""iOS-inspired notification window (Qt / Linux)."""
import sys
from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication, QDialog, QFrame, QGraphicsDropShadowEffect, QHBoxLayout,
    QLabel, QPushButton, QVBoxLayout,
)

WINDOW_WIDTH = 420
CARD_STYLE = '''
    QFrame#card {background:#F5F5F7; border:1px solid #E4E4E9; border-radius:24px;}
    QLabel {background:transparent; border:none; color:#1C1C1E; font-family:sans-serif;}
    QPushButton {border:none; border-radius:12px; padding:12px; font-size:13px; font-weight:bold;}
    QPushButton#approve {background:#007AFF; color:white;}
    QPushButton#approve:hover {background:#0062CC;}
    QPushButton#cancel {background:#E5E5EA; color:#3A3A3C;}
    QPushButton#cancel:hover {background:#D1D1D6;}
'''
LOGO_STYLE = 'background:#232F3E; color:#FF9900; border-radius:12px; font-weight:bold;'
APP_NAME_STYLE = 'font-size:11px; color:#636366; font-weight:bold;'
TIME_STYLE = 'color:#8E8E93;'
HEADING_STYLE = 'font-size:19px; font-weight:bold;'
TITLE_STYLE = 'font-size:15px; font-weight:bold;'
DESCRIPTION_STYLE = 'font-size:13px; color:#636366;'
FOOTNOTE_STYLE = 'font-size:10px; color:#636366;'


@dataclass(frozen=True)
class Message:
    heading: str
    title: str
    description: str = ''
    footnote: str = ''


@dataclass(frozen=True)
class Choice:
    label: str
    value: Any
    primary: bool = False


class NotificationWindow(QDialog):
    def __init__(self, message, choices):
        super().__init__()
        self.answer = None
        self._configure_window()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(self._card(message, choices))
        self.adjustSize()
        self._move_to_top_right()

    def _configure_window(self):
        self.setWindowTitle('AWS Builder Agent')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(WINDOW_WIDTH)

    def _card(self, message, choices):
        card = QFrame(objectName='card')
        card.setStyleSheet(CARD_STYLE)
        card.setGraphicsEffect(_shadow(card))
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        layout.addLayout(_header())
        for label in _texts(message):
            layout.addWidget(label)
        layout.addLayout(self._buttons(choices))
        return card

    def _buttons(self, choices):
        buttons = QHBoxLayout()
        for choice in choices:
            buttons.addWidget(_button(choice, self._choose))
        return buttons

    def _choose(self, value):
        self.answer = value
        self.accept()

    def _move_to_top_right(self):
        screen = QApplication.primaryScreen()
        if not screen:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 10, area.top() + 15)


def _header():
    header = QHBoxLayout()
    header.addWidget(_logo())
    header.addWidget(_label('AWS BUILDER AGENT', APP_NAME_STYLE))
    header.addStretch()
    header.addWidget(_label('agora', TIME_STYLE))
    return header


def _logo():
    logo = _label('AWS', LOGO_STYLE)
    logo.setFixedSize(46, 46)
    logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return logo


def _label(text, style):
    label = QLabel()
    label.setTextFormat(Qt.TextFormat.PlainText)  # Article text is untrusted.
    label.setText(text)
    label.setStyleSheet(style)
    return label


def _text(text, style):
    label = _label(text, style)
    label.setWordWrap(True)
    return label


def _texts(message):
    styled = [
        (message.heading, HEADING_STYLE),
        (message.title, TITLE_STYLE),
        (message.description, DESCRIPTION_STYLE),
        (message.footnote, FOOTNOTE_STYLE),
    ]
    return [_text(text, style) for text, style in styled if text]


def _button(choice, on_choose):
    button = QPushButton(choice.label, objectName='approve' if choice.primary else 'cancel')
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setAutoDefault(False)
    button.setDefault(False)
    button.clicked.connect(lambda: on_choose(choice.value))
    return button


def _shadow(parent):
    shadow = QGraphicsDropShadowEffect(parent)
    shadow.setBlurRadius(28)
    shadow.setOffset(0, 5)
    shadow.setColor(QColor(0, 0, 0, 65))
    return shadow


def ask(message, choices):
    """Show the window and return the chosen value, or None if it was dismissed."""
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    window = NotificationWindow(message, choices)
    window.exec()
    return window.answer


if __name__ == '__main__':
    print('Resposta:', ask(
        Message('Janela de teste', 'Building AI Agents with Amazon Bedrock',
                'Exemplo de notificação para validar a interface.'),
        [Choice('Agora não', False), Choice('Aprovar artigo', True, primary=True)],
    ))
