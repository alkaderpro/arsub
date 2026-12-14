from pathlib import Path
from subprocess import CompletedProcess

import arsub.ffmpeg as ffmpeg
from arsub.ffmpeg import build_burn_command, check_libass_harfbuzz, escape_filter_path


def test_escape_filter_path() -> None:
    assert escape_filter_path(Path("/tmp/a:b.ass")) == "/tmp/a\\:b.ass"
    assert escape_filter_path(Path("/tmp/a,b.ass")) == "/tmp/a\\,b.ass"


def test_build_burn_command_uses_no_shell_and_preview_duration() -> None:
    command = build_burn_command(
        "/usr/bin/ffmpeg",
        Path("/tmp/video.mp4"),
        Path("/tmp/subtitles.ass"),
        Path("/tmp/output.mp4"),
        preview=True,
    )

    assert command[:4] == ["/usr/bin/ffmpeg", "-hide_banner", "-y", "-i"]
    assert "shell" not in " ".join(command)
    assert command[command.index("-t") + 1] == "5"
    assert "-vf" in command
    assert "ass=" in " ".join(command)
    assert command[-1] == "/tmp/output.mp4"


def test_check_libass_harfbuzz_requires_harfbuzz_log(monkeypatch) -> None:
    def fake_run(command, **kwargs):
        assert command[command.index("-f") + 1] == "lavfi"
        assert kwargs["check"] is False
        return CompletedProcess(
            command,
            0,
            stdout="",
            stderr="libass API version 1.0; Shaper: FriBidi and HarfBuzz-ng",
        )

    monkeypatch.setattr(ffmpeg.subprocess, "run", fake_run)

    supported, error = check_libass_harfbuzz("ffmpeg")

    assert supported
    assert not error


def test_check_libass_harfbuzz_warns_when_build_hides_harfbuzz(monkeypatch) -> None:
    def fake_run(command, **kwargs):
        return CompletedProcess(
            command, 0, stdout="", stderr="libass Shaper: FriBidi only"
        )

    monkeypatch.setattr(ffmpeg.subprocess, "run", fake_run)

    supported, warning = check_libass_harfbuzz("ffmpeg")

    assert supported
    assert "HarfBuzz" in warning


def test_check_libass_harfbuzz_fails_when_probe_render_fails(monkeypatch) -> None:
    def fake_run(command, **kwargs):
        return CompletedProcess(command, 1, stdout="", stderr="No such filter: ass")

    monkeypatch.setattr(ffmpeg.subprocess, "run", fake_run)

    supported, error = check_libass_harfbuzz("ffmpeg")

    assert not supported
    assert "ASS" in error
