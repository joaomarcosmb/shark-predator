import pytest

from shark_predator import config as C
from shark_predator.agents.fish import CALM, FLEEING, Fish, Threat
from shark_predator.agents.shark import Shark
from shark_predator.ai.flee_controller import FleeController
from shark_predator.simulation.environment import Environment


def threat(prox: float, aggression: float = 0.0) -> Threat:
    return Threat(1.0, 0.0, prox, aggression)


def test_calm_becomes_fleeing_when_shark_is_inside_sense_radius():
    assert CALM.next(threat(0.5)) is FLEEING
    assert CALM.next(threat(1.0)) is CALM


def test_fleeing_returns_to_calm_when_shark_leaves():
    assert FLEEING.next(threat(0.5)) is FLEEING
    assert FLEEING.next(threat(1.0)) is CALM


def test_calm_reaction_has_no_force():
    fish = Fish(100, 100)
    assert CALM.react(fish, threat(1.0), FleeController()) == (0.0, 0.0)
    assert fish.w == 0.0 and fish.speed_scale == 1.0


def test_fleeing_reaction_pushes_away_from_shark():
    fish = Fish(100, 100)
    controller = FleeController()
    fx, fy = FLEEING.react(fish, threat(0.1), controller)
    assert fx > 0 and fy == 0
    assert fish.w > 0
    assert controller.calls == 1


def test_fatigue_grows_under_panic_and_recovers_when_calm():
    fish = Fish(100, 100)
    fish.w = 3.0
    FLEEING.update_fatigue(fish, 1.0)
    panicked = fish.fatigue
    assert panicked > 0
    fish.w = 0.0
    CALM.update_fatigue(fish, 1.0)
    assert fish.fatigue < panicked


def test_fatigue_is_clamped_to_unit_interval():
    fish = Fish(100, 100)
    fish.w = 3.0
    for _ in range(200):
        FLEEING.update_fatigue(fish, 1.0)
    assert fish.fatigue == 1.0
    fish.w = 0.0
    for _ in range(200):
        CALM.update_fatigue(fish, 1.0)
    assert fish.fatigue == 0.0


def test_flee_force_transitions_state_with_shark_distance():
    shark = Shark(Environment())
    controller = FleeController()
    near = Fish(shark.x + 50, shark.y)
    far = Fish(shark.x + C.SENSE_RADIUS + 100, shark.y)
    near.flee_force(shark, controller, 1 / 60)
    far.flee_force(shark, controller, 1 / 60)
    assert near.state is FLEEING
    assert far.state is CALM


def test_sense_reports_aggression_when_shark_closes_in():
    shark = Shark(Environment())
    shark.vx = C.SHARK_SPRINT
    fish = Fish(shark.x + 100, shark.y)
    t = fish.sense(shark)
    assert t.aggression == pytest.approx(1.0)
    assert t.prox == pytest.approx(100 / C.SENSE_RADIUS)
