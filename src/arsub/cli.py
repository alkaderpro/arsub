"""Command-line interface for arsub."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from arsub.ffmpeg import (
    FFmpegError,
    build_burn_command,
    check_libass_harfbuzz,
    require_ffmpeg,
    run_ffmpeg,
    validate_inputs,
)
from arsub.presets import resolve_font
from arsub.subtitles import generate_ass, parse_srt


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""

    parser = argparse.ArgumentParser(
        prog="arsub",
        description="Arabic RTL subtitle tools built on FFmpeg.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    burn = commands.add_parser(
        "burn",
        help="Burn an SRT subtitle file into a video.",
        description="Convert SRT to ASS and burn Arabic RTL subtitles into video.",
    )
    burn.add_argument("video", type=Path, help="Input video file")
    burn.add_argument("subtitles", type=Path, help="Input SRT file")
    burn.add_argument("-o", "--output", type=Path, required=True, help="Output video")
    burn.add_argument("--font", help="Arabic font family (e.g. Cairo)")
    burn.add_argument(
        "--font-size",
        type=int,
        default=52,
        metavar="PIXELS",
        help="Subtitle font size from 12 to 200 (default: 52)",
    )
    burn.add_argument(
        "--position",
        choices=("top", "center", "bottom"),
        default="bottom",
        help="Vertical subtitle position (default: bottom)",
    )
    burn.add_argument(
        "--preview",
        action="store_true",
        help="Export only the first 5 seconds",
    )
    burn.add_argument(
        "--encoding",
        default="utf-8",
        help="Subtitle file encoding (default: utf-8)",
    )
    return parser


def run_burn(args: argparse.Namespace) -> int:
    """Convert and burn subtitles using FFmpeg."""

    video: Path = args.video.expanduser().resolve()
    subtitles: Path = args.subtitles.expanduser().resolve()
    output: Path = args.output.expanduser().resolve()

    validate_inputs(video, subtitles)
    if output in (video, subtitles):
        raise ValueError("Output path must differ from the input video and subtitles.")
    if not 12 <= args.font_size <= 200:
        raise ValueError("Font size must be between 12 and 200.")

    executable = require_ffmpeg()
    supported, message = check_libass_harfbuzz(executable)
    if not supported:
        raise FFmpegError(message)
    if message:
        print(f"Warning: {message}", file=sys.stderr)

    font, warning = resolve_font(args.font)
    if warning:
        print(f"Warning: {warning}", file=sys.stderr)
    cues = parse_srt(subtitles, encoding=args.encoding)
    if not cues:
        raise ValueError("No valid subtitle cues were found.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="arsub-") as temp_dir:
        ass_file = Path(temp_dir) / "subtitles.ass"
        ass_file.write_text(
            generate_ass(
                cues,
                font_name=font,
                font_size=args.font_size,
                position=args.position,
            ),
            encoding="utf-8",
        )
        command = build_burn_command(
            executable,
            video,
            ass_file,
            output,
            preview=args.preview,
        )
        run_ffmpeg(command)
    print(f"Created: {output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the arsub CLI."""

    parser = create_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "burn":
            return run_burn(args)
        parser.error(f"Unknown command: {args.command}")
    except (
        FFmpegError,
        FileNotFoundError,
        UnicodeDecodeError,
        OSError,
        ValueError,
    ) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 2
