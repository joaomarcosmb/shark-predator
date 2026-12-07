from shark_predator.simulation.spatial_hash import SpatialHash


def test_query_returns_neighbouring_cells_only():
    g = SpatialHash(10)
    g.insert(0, 5, 5)
    g.insert(1, 14, 5)
    g.insert(2, 95, 95)
    assert set(g.query(5, 5)) == {0, 1}


def test_clear_empties_grid():
    g = SpatialHash(10)
    g.insert(0, 5, 5)
    g.clear()
    assert g.query(5, 5) == []


def test_negative_coordinates_land_in_distinct_cells():
    g = SpatialHash(10)
    g.insert(0, -5, -5)
    g.insert(1, 5, 5)
    assert set(g.query(-5, -5)) == {0, 1}
    assert g.query(55, 55) == []
