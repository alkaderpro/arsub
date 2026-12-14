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


def _probe_render(executable: str, temp_dir: str) -> tuple[bool, str]:
    """Render one frame with the ASS filter and return (ok, combined output)."""

    ass_file = Path(temp_dir) / "probe.ass"
    out_file = Path(temp_dir) / "probe.raw"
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
            "color=c=black:s=320x180:d=0.1",
            "-vf",
            f"ass={escape_filter_path(ass_file)}",
            "-frames:v",
            "1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            str(out_file),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0, result.stdout + result.stderr


def _lists_ass_filter(executable: str) -> bool:
    """Return True when FFmpeg's filter list includes the ASS filter."""

    result = subprocess.run(
        [executable, "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        check=False,
    )
    for line in (result.stdout or "").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "ass":
            return True
    return False


def check_libass_harfbuzz(executable: str) -> tuple[bool, str]:
    """Verify the ASS filter works and report shaping support.

    Returns ``(supported, message)``. When ``supported`` is True the message may
    hold a warning (HarfBuzz not reported, or a probe render that failed even
    though the build lists the filter).
    """

    with tempfile.TemporaryDirectory(prefix="arsub-check-") as temp_dir:
        rendered, output = _probe_render(executable, temp_dir)

    if rendered:
        if "harfbuzz" not in output.lower():
            return True, (
                "FFmpeg's libass build did not report HarfBuzz; Arabic shaping "
                "may look wrong. If subtitles render incorrectly, install FFmpeg "
                "built with libass and HarfBuzz."
            )
        return True, ""

    detail = " ".join(
        line.strip() for line in output.strip().splitlines()[-3:] if line.strip()
    )
    # A probe render can fail for environment reasons (odd muxers, sandboxes)
    # even when the build supports ASS, so check the filter list before calling
    # the build unsupported.
    if _lists_ass_filter(executable):
        message = "FFmpeg lists the ASS filter but a probe render failed"
        if detail:
            message = f"{message}: {detail}"
        return True, f"{message}. Rendering may still work; check the first burn."

    message = (
        "FFmpeg does not include the ASS subtitle filter. "
        "Install FFmpeg built with libass and HarfBuzz."
    )
    if detail:
        message = f"{message} FFmpeg said: {detail}"
    return False, message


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
