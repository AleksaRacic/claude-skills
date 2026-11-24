import numpy as np

from ttviz.tt import chip_icon, galaxy_mesh, ring_layout, tensix_grid


def test_tensix_grid_matches_blackhole_by_default():
    grid = tensix_grid()
    assert len(grid) == 10 and all(len(row) == 14 for row in grid)
    assert grid.n_cores == 140


def test_tensix_grid_is_row_major_top_to_bottom():
    grid = tensix_grid(3, 2)
    assert grid[0][0].get_y() > grid[1][0].get_y()
    assert grid[0][1].get_x() > grid[0][0].get_x()


def test_chip_icon_exposes_body_and_label():
    chip = chip_icon("0")
    assert chip.body is not None and chip.name == "0"


def test_galaxy_mesh_is_8_by_4():
    mesh = galaxy_mesh()
    assert len(mesh) == 8 and all(len(row) == 4 for row in mesh)


def test_ring_layout_places_points_on_a_circle_in_order():
    points = ring_layout(8, radius=2.0)
    assert len(points) == 8
    assert np.allclose([np.linalg.norm(p[:2]) for p in points], 2.0)
    # Starts at the top and goes clockwise
    assert points[0][1] > 1.99 and points[1][0] > 0
