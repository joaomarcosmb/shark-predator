from shark_predator import config as C
from shark_predator.simulation.world import PLAYING, WON, World


def move_to_pen(world: World, count: int) -> None:
    pen = world.env.pen
    cx, cy = pen.x + pen.w / 2, pen.y + pen.h / 2
    for f in world.fish[:count]:
        f.x, f.y = cx, cy


def test_starts_playing():
    assert World(n_fish=20).phase is PLAYING


def test_stays_playing_below_win_fraction():
    w = World(n_fish=20)
    move_to_pen(w, 10)
    w.phase = w.phase.tick(w, 0.0)
    assert w.phase is PLAYING


def test_wins_when_fraction_inside_pen():
    w = World(n_fish=20)
    move_to_pen(w, int(C.WIN_FRACTION * 20) + 1)
    w.phase = w.phase.tick(w, 0.0)
    assert w.phase is WON and w.won


def test_time_stops_after_win():
    w = World(n_fish=20)
    w.phase = WON
    t = w.time
    w.update(1 / 60, (0, 0))
    assert w.time == t


def test_won_is_terminal_and_reset_restarts():
    w = World(n_fish=20)
    w.phase = WON
    assert w.phase.tick(w, 1.0) is WON
    w.reset()
    assert w.phase is PLAYING and w.time == 0.0
