from manim import Square, VMobject

from ttviz.blocks import cell_grid, lower_triangle, token_chip
from ttviz.captions import reading_time


def test_reading_time_has_a_floor():
    assert reading_time("Hi") == 2.0


def test_reading_time_grows_with_words():
    short = reading_time("Prefill reads the prompt.")
    long = reading_time("Prefill reads the whole prompt in one pass, building the KV cache for every layer.")
    assert long > short


def test_cell_grid_is_indexed_row_then_column():
    grid = cell_grid(3, 5)
    assert len(grid) == 3
    assert all(len(row) == 5 for row in grid)
    assert isinstance(grid[2][4], Square)
    # Rows run top to bottom, columns left to right
    assert grid[0][0].get_y() > grid[1][0].get_y()
    assert grid[0][1].get_x() > grid[0][0].get_x()


def test_lower_triangle_fills_the_bottom_left_half():
    tri = lower_triangle(2.0)
    assert isinstance(tri, VMobject)
    assert abs(tri.width - 2.0) < 1e-6 and abs(tri.height - 2.0) < 1e-6
    # Its centre of mass sits below and left of the square's centre
    centre = tri.get_center_of_mass()
    assert centre[0] < tri.get_center()[0] and centre[1] < tri.get_center()[1]


def test_token_chip_holds_its_word():
    chip = token_chip("prefill")
    assert chip.word == "prefill"
