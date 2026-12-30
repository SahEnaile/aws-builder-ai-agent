"""iOS-inspired approval window (Qt / Linux)."""
import sys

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
URL_STYLE = 'font-size:10px; color:#636366;'


class ArticleNotification(QDialog):
    def __init__(self, title, description, url):
        super().__init__()
        self._configure_window()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(self._card(title, description, url))
        self.adjustSize()
        self._move_to_top_right()

    def _configure_window(self):
        self.setWindowTitle('AWS Builder Agent')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(WINDOW_WIDTH)

    def _card(self, title, description, url):
        card = QFrame(objectName='card')
        card.setStyleSheet(CARD_STYLE)
        card.setGraphicsEffect(_shadow(card))
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        layout.addLayout(_header())
        layout.addWidget(_text('Novo artigo encontrado!', HEADING_STYLE))
        layout.addWidget(_text(title, TITLE_STYLE))
        layout.addWidget(_text(description, DESCRIPTION_STYLE))
        layout.addWidget(_text(url, URL_STYLE))
        layout.addLayout(self._buttons())
        return card

    def _buttons(self):
        buttons = QHBoxLayout()
        buttons.addWidget(_button('Agora não', 'cancel', self.reject))
        buttons.addWidget(_button('Aprovar artigo', 'approve', self.accept))
        return buttons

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


def _button(text, name, on_click):
    button = QPushButton(text, objectName=name)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setAutoDefault(False)
    button.setDefault(False)
    button.clicked.connect(on_click)
    return button


def _shadow(parent):
    shadow = QGraphicsDropShadowEffect(parent)
    shadow.setBlurRadius(28)
    shadow.setOffset(0, 5)
    shadow.setColor(QColor(0, 0, 0, 65))
    return shadow


def ask_approval(title, description, url):
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    dialog = ArticleNotification(title, description, url)
    return dialog.exec() == QDialog.DialogCode.Accepted


if __name__ == '__main__':
    approved = ask_approval('Building AI Agents with Amazon Bedrock',
                            'Exemplo de notificação para validar a interface.',
                            'https://builder.aws.com/content/example')
    print(f'Artigo aprovado: {approved}')
