from pathlib import Path

import pytest

from arsub.subtitles import ass_timestamp, clean_text, generate_ass, parse_srt

DATA = Path(__file__).parent / "data" / "arabic_mixed.srt"


def test_parse_srt_preserves_diacritics_numbers_and_mixed_text() -> None:
    cues = parse_srt(DATA)

    assert len(cues) == 2
    assert "مَرْحَبًا" in cues[0].text
    assert "2.0" in cues[0].text
    assert "arsub" in cues[0].text
    assert "٠١٢٣٤" in cues[1].text
    assert "English" in cues[1].text


def test_ass_timestamp_converts_milliseconds() -> None:
    assert ass_timestamp("01:02:03,450") == "1:02:03.45"
    assert ass_timestamp("00:00:05,500") == "0:00:05.50"


def test_clean_text_preserves_arabic_marks_and_join_controls() -> None:
    assert clean_text("مَرْحَب\u200dا\u200f!") == "مَرْحَب\u200dا!"


def test_generate_ass_uses_utf8_rtl_friendly_centered_style() -> None:
    cues = parse_srt(DATA)
    ass = generate_ass(cues, font_name="Cairo")

    assert "[Script Info]" in ass
    assert "Style: Default,Cairo" in ass
    assert "Alignment, MarginL" in ass
    assert ",2,70,70,35,1" in ass
    assert "مَرْحَبًا" in ass


@pytest.mark.parametrize(
    ("position", "alignment"),
    [
        ("bottom", ",2,70,70,35,1"),
        ("center", ",5,70,70,35,1"),
        ("top", ",8,70,70,35,1"),
    ],
)
def test_generate_ass_sets_position(position: str, alignment: str) -> None:
    ass = generate_ass(parse_srt(DATA), position=position)

    assert alignment in ass


def test_generate_ass_rejects_invalid_style_options() -> None:
    cues = parse_srt(DATA)

    with pytest.raises(ValueError, match="Font size"):
        generate_ass(cues, font_size=201)
    with pytest.raises(ValueError, match="position"):
        generate_ass(cues, position="left")
    with pytest.raises(ValueError, match="Font name"):
        generate_ass(cues, font_name="Cairo,Unsafe")
