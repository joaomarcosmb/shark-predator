import random

from shark_predator.agents.fish import Fish
from shark_predator.simulation.flock import Flock


def still(x: float, y: float) -> Fish:
    f = Fish(x, y)
    f.vx = f.vy = 0.0
    return f


def test_pair_checks_stay_below_total_pairs():
    random.seed(7)
    fish = [Fish(random.uniform(0, 1200), random.uniform(0, 700)) for _ in range(100)]
    flock = Flock()
    flock.rebuild(fish)
    for i in range(len(fish)):
        flock.force(i, fish)
    assert 0 < flock.pair_checks < len(fish) * (len(fish) - 1)


def test_isolated_fish_has_no_force():
    fish = [Fish(100, 100), Fish(900, 600)]
    flock = Flock()
    flock.rebuild(fish)
    assert flock.force(0, fish) == (0.0, 0.0)


def test_close_neighbours_repel():
    a, b = still(100, 100), still(104, 100)
    flock = Flock()
    flock.rebuild([a, b])
    assert flock.force(0, [a, b])[0] < 0
    assert flock.force(1, [a, b])[0] > 0


def test_rebuild_resets_pair_checks_and_follows_movement():
    a, b = still(100, 100), still(104, 100)
    fish = [a, b]
    flock = Flock()
    flock.rebuild(fish)
    flock.force(0, fish)
    assert flock.pair_checks == 1
    b.x, b.y = 900, 600
    flock.rebuild(fish)
    assert flock.pair_checks == 0
    assert flock.force(0, fish) == (0.0, 0.0)
