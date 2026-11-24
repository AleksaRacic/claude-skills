from ttviz.mem import LEVEL_COLORS, cache_line, latency_bar, mem_box


def test_mem_box_fits_text_inside():
    box = mem_box("L1d", "32 KB · 3 cycles", width=1.6)
    assert box.title.width <= box.box.width


def test_cache_line_has_requested_slots():
    line = cache_line(8)
    assert len(line) == 8
    assert abs(line.width - 8 * 0.32) < 1e-6


def test_latency_bar_scales_and_keeps_tiny_values_visible():
    assert abs(latency_bar(120, 240, max_width=8).width - 4.0) < 1e-6
    assert latency_bar(0.001, 240).width > 0


def test_every_level_has_a_color():
    assert set(LEVEL_COLORS) == {"reg", "L1", "L2", "L3", "DRAM", "disk"}
