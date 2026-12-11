"""Janela de aprovação inspirada no iOS (Qt / Linux)."""
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication, QDialog, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGraphicsDropShadowEffect,
)

_app = None


class ArticleNotification(QDialog):
    def __init__(self, title, description, url='', heading='Novo artigo encontrado!',
                 approve='Aprovar artigo', cancel='Agora não'):
        super().__init__()
        self.setWindowTitle('AWS Builder Agent')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(420)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 18)
        card = QFrame(objectName='card')
        card.setStyleSheet('''
            QFrame#card {background:#F5F5F7; border:1px solid #E4E4E9; border-radius:24px;}
            QLabel {background:transparent; border:none; color:#1C1C1E; font-family:sans-serif;}
            QPushButton {border:none; border-radius:12px; padding:12px; font-size:13px; font-weight:bold;}
            QPushButton#approve {background:#007AFF; color:white;}
            QPushButton#approve:hover {background:#0062CC;}
            QPushButton#cancel {background:#E5E5EA; color:#3A3A3C;}
            QPushButton#cancel:hover {background:#D1D1D6;}
        ''')
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(28)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(0, 0, 0, 65))
        card.setGraphicsEffect(shadow)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        header = QHBoxLayout()
        logo = QLabel('AWS')
        logo.setFixedSize(46, 46)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet('background:#232F3E; color:#FF9900; border-radius:12px; font-weight:bold;')
        header.addWidget(logo)
        app_name = QLabel('AWS BUILDER AGENT')
        app_name.setStyleSheet('font-size:11px; color:#636366; font-weight:bold;')
        header.addWidget(app_name)
        header.addStretch()
        now = QLabel('agora')
        now.setStyleSheet('color:#8E8E93;')
        header.addWidget(now)
        layout.addLayout(header)
        for value, style in [
            (heading, 'font-size:19px; font-weight:bold;'),
            (title, 'font-size:15px; font-weight:bold;'),
            (description, 'font-size:13px; color:#636366;'),
            (url, 'font-size:10px; color:#636366;'),
        ]:
            if not value:
                continue
            label = QLabel()
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setText(value)
            label.setWordWrap(True)
            label.setStyleSheet(style)
            layout.addWidget(label)
        buttons = QHBoxLayout()
        for text, name, handler in [(cancel, 'cancel', self.reject), (approve, 'approve', self.accept)]:
            button = QPushButton(text, objectName=name)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setAutoDefault(False)
            button.setDefault(False)
            button.clicked.connect(handler)
            buttons.addWidget(button)
        layout.addLayout(buttons)
        outer.addWidget(card)
        self.adjustSize()
        screen = QApplication.primaryScreen()
        if screen:
            g = screen.availableGeometry()
            self.move(g.right() - self.width() - 10, g.top() + 15)


def notify_article(title, description, url='', **kwargs):
    global _app
    _app = QApplication.instance() or QApplication(sys.argv[:1])
    _app.setQuitOnLastWindowClosed(False)
    dialog = ArticleNotification(title, description, url, **kwargs)
    return dialog.exec() == QDialog.DialogCode.Accepted


if __name__ == '__main__':
    approved = notify_article('Building AI Agents with Amazon Bedrock',
                              'Exemplo de notificação para validar a interface.')
    print(f'Artigo aprovado: {approved}')
