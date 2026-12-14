import pytest

from arsub.cli import create_parser


def test_burn_command_parses_visual_options() -> None:
    args = create_parser().parse_args(
        [
            "burn",
            "movie.mp4",
            "subs.srt",
            "-o",
            "out.mp4",
            "--font",
            "Cairo",
            "--font-size",
            "64",
            "--position",
            "top",
            "--preview",
        ]
    )

    assert args.command == "burn"
    assert args.font == "Cairo"
    assert args.font_size == 64
    assert args.position == "top"
    assert args.preview


def test_burn_requires_output_path() -> None:
    with pytest.raises(SystemExit):
        create_parser().parse_args(["burn", "movie.mp4", "subs.srt"])
