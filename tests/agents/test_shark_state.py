from shark_predator import config as C
from shark_predator.agents.shark import CRUISE, SPRINT, Shark
from shark_predator.simulation.environment import Environment


def test_state_transitions():
    assert CRUISE.on_input(True) is SPRINT
    assert CRUISE.on_input(False) is CRUISE
    assert SPRINT.on_input(False) is CRUISE
    assert SPRINT.on_input(True) is SPRINT


def test_top_speed_per_state():
    assert CRUISE.top_speed == C.SHARK_CRUISE
    assert SPRINT.top_speed == C.SHARK_SPRINT


def test_sprint_makes_shark_faster():
    def final_speed(sprint: bool) -> float:
        s = Shark(Environment())
        s.set_sprint(sprint)
        for _ in range(120):
            s.update(1 / 60, s.x + 5000, s.y)
        return s.speed

    assert final_speed(True) > final_speed(False)


def test_shark_stays_inside_screen():
    s = Shark(Environment())
    for _ in range(300):
        s.update(1 / 60, -500, -500)
    assert 15 <= s.x <= C.W - 15 and 15 <= s.y <= C.H - 15
