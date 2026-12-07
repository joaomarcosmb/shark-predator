from shark_predator.ai.flee_controller import FleeController


def test_close_threat_flees_harder_than_far_one():
    c = FleeController()
    near = c.infer(0.1, 0.0, 0.0)["w_fuga"]
    far = c.infer(0.95, 0.0, 0.0)["w_fuga"]
    assert near > far
    assert far < 0.5


def test_tired_fish_is_slower_than_rested_one():
    c = FleeController()
    rested = c.infer(0.1, 0.0, 0.0)["vel"]
    tired = c.infer(0.1, 1.0, 0.0)["vel"]
    assert tired < rested


def test_aggressive_approach_raises_flee_weight_at_medium_distance():
    c = FleeController()
    calm = c.infer(0.5, 0.0, 0.0)["w_fuga"]
    aggressive = c.infer(0.5, 0.0, 1.0)["w_fuga"]
    assert aggressive > calm


def test_calls_counter_increments():
    c = FleeController()
    c.infer(0.5, 0.5, 0.5)
    c.infer(0.5, 0.5, 0.5)
    assert c.calls == 2
