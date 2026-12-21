import json

import pytest

from traveldreamer import fontsizes, fonts


def test_the_table_matches_the_bundled_fonts():
    """If a font file or Pillow's renderer changes, re-run `python -m traveldreamer.fontsizes`."""
    assert fonts.bundled()
    assert json.loads(fontsizes.PATH.read_text()) == fontsizes.build()


@pytest.mark.parametrize("role", ["display", "bold", "body"])
def test_every_listed_size_has_one_stem_width(role):
    table = fonts.sizes(role)
    assert table
    for size in table:
        m = fontsizes.measure(role, size)
        assert len(m["letters"]) == 1, (role, size, m)
    for size in fonts.sizes(role, "5"):
        m = fontsizes.measure(role, size)
        assert m["digits"] == m["letters"], (role, size, m)


def test_digits_get_the_stricter_list():
    assert set(fonts.sizes("bold", "5")) <= set(fonts.sizes("bold", "a"))
    assert fonts.snap("bold", 18, "flight") == 18            # even for letters
    assert fonts.snap("bold", 18, "27h") != 18               # but not once there are digits


def test_snap_picks_the_nearest_even_size_and_the_larger_on_a_tie():
    assert fonts.snap("display", 40) == 40
    assert fonts.snap("bold", 14) == 15
    assert fonts.snap("bold", 16, "a") == 15
    assert fonts.snap("bold", 19, "a") in (18, 20)
    sizes = fonts.sizes("bold", "a")
    assert all(fonts.snap("bold", s, "a") == s for s in sizes)


def test_fit_only_uses_even_sizes_unless_it_would_cut_the_text():
    f, text = fonts.fit("bold", "Pyramids of Giza", 18, 400, 16)
    assert text == "Pyramids of Giza" and f.size in fonts.sizes("bold", text)
    f, text = fonts.fit("bold", "Pyramids of Giza and the Nile", 18, 150, 16)       # too long: shrinks, never below 15
    assert f.size in fonts.sizes("bold", text) and f.size >= 15
    f, text = fonts.fit("bold", "Usually 86–106°F in September", 16, 200, 12)        # only an uneven size fits
    assert text == "Usually 86–106°F in September" and f.size >= 12


def test_without_the_bundled_fonts_every_size_is_allowed(monkeypatch):
    monkeypatch.setattr(fonts, "bundled", lambda: False)
    fonts._even.cache_clear()
    try:
        assert fonts.sizes("bold") is None and fonts.snap("bold", 14) == 14
    finally:
        fonts._even.cache_clear()
