from ..domain.review import ReviewStatus
from .notification import Choice, Message, ask

APPROVAL_CHOICES = [
    Choice('Agora não', False),
    Choice('Aprovar artigo', True, primary=True),
]
DECISION_CHOICES = [
    Choice('Depois', ReviewStatus.PENDING),
    Choice('Ignorar', ReviewStatus.SKIPPED),
    Choice('Já publiquei', ReviewStatus.REVIEWED, primary=True),
]


class DesktopReviewer:
    """Asks through desktop windows, so it also works without a terminal."""

    def show(self, message):
        print(message, flush=True)

    def pause(self, message):
        self.show(message)
        ask(Message('Atenção', message, 'O navegador fecha ao continuar.'),
            [Choice('Continuar', None, primary=True)])

    def acknowledge(self, rejection):
        self.show(f'{rejection} Artigo descartado nesta execução.')

    def approves(self, article):
        message = Message('Novo artigo encontrado!', article.title, article.preview, str(article.url))
        return bool(ask(message, APPROVAL_CHOICES))

    def decide(self):
        message = Message('Rascunho inserido!', 'Revise e publique no navegador.',
                          'Só responda depois de terminar: o navegador fecha em seguida.')
        return ask(message, DECISION_CHOICES) or ReviewStatus.PENDING


class InspectingReviewer(DesktopReviewer):
    """Keeps the browser open on a rejected article so it can be inspected."""

    def acknowledge(self, rejection):
        self.pause(f'{rejection} Inspecione a página.')
