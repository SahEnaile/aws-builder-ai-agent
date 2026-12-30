import pytest

from src.application.sign_in_guard import SignInGuard


class FakeSite:
    def __init__(self, *states):
        self.states = list(states)
        self.reloads = 0

    def is_signed_in(self):
        return self.states.pop(0)

    def open_home(self):
        self.reloads += 1


class FakeReviewer:
    def __init__(self, confirms):
        self.confirms = confirms
        self.requests = 0

    def show(self, message):
        pass

    def confirms_sign_in(self):
        self.requests += 1
        return self.confirms


@pytest.mark.parametrize('states,confirms,allowed,requests', [
    ([True], True, True, 0),
    ([False, True], True, True, 1),
    ([False, False, True], True, True, 2),
    ([False], False, False, 1),
])
def test_only_continues_with_confirmed_session(states, confirms, allowed, requests):
    site, reviewer = FakeSite(*states), FakeReviewer(confirms)
    assert SignInGuard(site, reviewer).ensure() is allowed
    assert reviewer.requests == requests
    assert site.reloads == (requests if confirms else 0)
