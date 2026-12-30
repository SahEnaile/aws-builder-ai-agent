from ..domain.review import ReviewStatus
from .notification import ask_approval

DECISIONS = {'r': ReviewStatus.REVIEWED, 's': ReviewStatus.SKIPPED}
DECISION_PROMPT = 'Digite r para registrar como revisado, s para ignorar, ou Enter para sair: '


class DesktopReviewer:
    """Talks to the person through the terminal and a desktop notification."""

    def show(self, message):
        print(message)

    def pause(self, message):
        input(f'{message}\nPressione Enter para continuar.')

    def acknowledge(self, rejection):
        self.show(f'{rejection} Artigo descartado nesta execução.')

    def approves(self, article):
        return ask_approval(article.title, article.preview, str(article.url))

    def decide(self):
        answer = input(DECISION_PROMPT).strip().lower()
        return DECISIONS.get(answer, ReviewStatus.PENDING)


class InspectingReviewer(DesktopReviewer):
    """Keeps the browser open on a rejected article so it can be inspected."""

    def acknowledge(self, rejection):
        self.pause(f'{rejection} Inspecione a página.')
