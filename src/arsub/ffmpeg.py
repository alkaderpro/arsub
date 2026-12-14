"""FFmpeg command construction and execution."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from arsub.subtitles import SubtitleCue, generate_ass


class FFmpegError(RuntimeError):
    """Raised for FFmpeg availability or execution problems."""


def require_ffmpeg() -> str:
    """Return the FFmpeg executable or raise a clear error."""

    executable = shutil.which("ffmpeg")
    if executable is None:
        raise FFmpegError(
            "FFmpeg was not found. Install it with "
            "`apt-get install ffmpeg` or `brew install ffmpeg`."
        )
    return executable


def validate_inputs(video: Path, subtitles: Path) -> None:
    """Validate input files before invoking FFmpeg."""

    if not video.is_file():
        raise FileNotFoundError(f"Video file not found: {video}")
    if not subtitles.is_file():
        raise FileNotFoundError(f"Subtitle file not found: {subtitles}")
    if video.stat().st_size == 0:
        raise ValueError(f"Video file is empty: {video}")
    if subtitles.stat().st_size == 0:
        raise ValueError(f"Subtitle file is empty: {subtitles}")


def check_libass_harfbuzz(executable: str) -> tuple[bool, str]:
    """Verify the ASS filter initializes libass with its HarfBuzz shaper."""

    with tempfile.TemporaryDirectory(prefix="arsub-check-") as temp_dir:
        ass_file = Path(temp_dir) / "probe.ass"
        cue = SubtitleCue("0:00:00.00", "0:00:00.10", "مَرْحَبًا 123 English")
        ass_file.write_text(generate_ass([cue]), encoding="utf-8")
        result = subprocess.run(
            [
                executable,
                "-hide_banner",
                "-loglevel",
                "verbose",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=16x16:d=0.1",
                "-vf",
                f"ass={escape_filter_path(ass_file)}",
                "-frames:v",
                "1",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    output = result.stdout + result.stderr
    has_harfbuzz = "harfbuzz" in output.lower()
    if result.returncode != 0:
        detail = " ".join(
            line.strip()
            for line in result.stderr.strip().splitlines()[-3:]
            if line.strip()
        )
        message = (
            "FFmpeg could not initialize the ASS subtitle filter. "
            "Install FFmpeg built with libass and HarfBuzz."
        )
        if detail:
            message = f"{message} FFmpeg said: {detail}"
        return False, message
    if not has_harfbuzz:
        # Some builds (notably the Homebrew bottle on macOS) render ASS text
        # correctly but never mention HarfBuzz in their logs. A successful
        # probe render is the source of truth; HarfBuzz stays a warning.
        return True, (
            "FFmpeg's libass build did not report HarfBuzz; Arabic shaping may "
            "look wrong. If subtitles render incorrectly, install FFmpeg built "
            "with libass and HarfBuzz."
        )
    return True, ""


def escape_filter_path(path: Path) -> str:
    """Escape a path for FFmpeg's filter parser."""

    return "".join(
        f"\\{character}" if character in "\\':,[];" else character
        for character in str(path)
    )


def build_burn_command(
    executable: str,
    video: Path,
    ass_file: Path,
    output: Path,
    preview: bool = False,
) -> list[str]:
    """Build an FFmpeg command without shell=True."""

    command = [
        executable,
        "-hide_banner",
        "-y",
        "-i",
        str(video),
        "-vf",
        f"ass={escape_filter_path(ass_file)}",
    ]
    if preview:
        command.extend(["-t", "5"])
    command.extend(["-c:v", "libx264", "-preset", "medium", "-crf", "23"])
    command.extend(["-c:a", "copy", str(output)])
    return command


def run_ffmpeg(command: list[str]) -> None:
    """Run FFmpeg and surface its stderr without a shell."""

    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        detail = result.stderr.strip()
        raise FFmpegError(detail or "FFmpeg failed without an error message.")
