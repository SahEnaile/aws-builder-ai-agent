from .ports import Reviewer, SignInSite


class SignInGuard:
    """Makes sure the session is valid before any article is touched."""

    def __init__(self, site: SignInSite, reviewer: Reviewer):
        self._site = site
        self._reviewer = reviewer

    def ensure(self) -> bool:
        while not self._site.is_signed_in():
            self._reviewer.show('Login não confirmado.')
            if not self._reviewer.confirms_sign_in():
                self._reviewer.show('Execução encerrada sem login.')
                return False
            self._site.open_home()
        return True
