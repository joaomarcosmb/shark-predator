import pytest

from shark_predator.ai.fuzzy import Mamdani, Variable, trap, tri


def test_trap_vertices_and_slopes():
    mf = trap(0, 2, 4, 6)
    assert mf(-1) == 0 and mf(7) == 0
    assert mf(1) == pytest.approx(0.5)
    assert mf(2) == mf(3) == mf(4) == 1
    assert mf(5) == pytest.approx(0.5)


def test_trap_left_and_right_shoulders():
    left = trap(0, 0, 1, 2)
    right = trap(0, 1, 2, 2)
    assert left(0) == 1
    assert right(2) == 1


def test_tri_peaks_at_b():
    mf = tri(0, 1, 2)
    assert mf(1) == 1
    assert mf(0.5) == pytest.approx(0.5)


def _engine() -> Mamdani:
    x = Variable("x", 0, 1, {"low": trap(0, 0, 0.2, 0.5), "high": trap(0.5, 0.8, 1, 1)})
    y = Variable("y", 0, 10, {"small": trap(0, 0, 2, 4), "big": trap(6, 8, 10, 10)})
    rules = [([("x", "low")], {"y": "small"}), ([("x", "high")], {"y": "big"})]
    return Mamdani([x], [y], rules)


def test_infer_follows_rule_direction():
    eng = _engine()
    assert eng.infer({"x": 0.0})["y"] < 3
    assert eng.infer({"x": 1.0})["y"] > 7


def test_infer_without_firing_rule_returns_midpoint():
    x = Variable("x", 0, 1, {"low": trap(0, 0, 0.1, 0.2)})
    y = Variable("y", 0, 10, {"small": trap(0, 0, 2, 4)})
    eng = Mamdani([x], [y], [([("x", "low")], {"y": "small"})])
    assert eng.infer({"x": 0.9})["y"] == pytest.approx(5.0)


def test_and_uses_minimum_strength():
    a = Variable("a", 0, 1, {"on": trap(0, 0, 1, 1)})
    b = Variable("b", 0, 1, {"on": trap(0, 0, 0, 1)})
    y = Variable("y", 0, 1, {"s": trap(0, 0, 1, 1)})
    eng = Mamdani([a, b], [y], [([("a", "on"), ("b", "on")], {"y": "s"})])
    assert eng.infer({"a": 1.0, "b": 1.0})["y"] == pytest.approx(0.5)
