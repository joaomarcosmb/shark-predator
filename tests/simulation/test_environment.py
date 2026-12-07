import math

from shark_predator import config as C
from shark_predator.simulation.environment import Environment, Pen


def test_pen_contains_interior_but_not_walls_or_outside():
    pen = Pen()
    assert pen.contains(pen.x + pen.w / 2, pen.y + pen.h / 2)
    assert not pen.contains(pen.x + 1, pen.y + pen.h / 2)
    assert not pen.contains(0, 0)


def test_pen_has_gate_gap_on_left_side():
    pen = Pen()
    mid_gate = (C.GATE_Y0 + C.GATE_Y1) / 2
    left_walls = [w for w in pen.walls if w[0] == pen.x and w[2] == pen.thickness]
    assert all(not (w[1] <= mid_gate <= w[1] + w[3]) for w in left_walls)


def test_push_out_is_zero_far_from_obstacles():
    assert Environment().push_out(40, 40, 4, 32) == (0.0, 0.0, 0.0, 0.0)


def test_push_out_expels_point_from_inside_rock():
    env = Environment()
    ox, oy, r = env.rocks[0]
    _, _, hx, hy = env.push_out(ox + 5, oy, 4, 1.0)
    assert hx > 0
    assert math.hypot(ox + 5 + hx - ox, oy + hy - oy) >= r + 4 - 1e-6


def test_soft_force_points_away_and_is_bounded():
    env = Environment()
    ox, oy, r = env.rocks[0]
    fx, fy, hx, hy = env.push_out(ox + r + 4 + 10, oy, 4, 32)
    assert fx > 0 and (hx, hy) == (0.0, 0.0)
    assert math.hypot(fx, fy) <= 1.0


def test_point_inside_wall_exits_through_shortest_side():
    env = Environment()
    x, y, w, h = env.pen.walls[0]
    _, _, hx, hy = env.push_out(x + w / 2, y + 1, 0, 1.0)
    assert hy < 0


def test_boundary_force_points_inward():
    fx, fy = Environment.boundary_force(5, C.H - 5)
    assert fx > 0 and fy < 0
    assert Environment.boundary_force(C.W / 2, C.H / 2) == (0.0, 0.0)
