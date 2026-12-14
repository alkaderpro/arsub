import shutil

import pytest

from arsub.ffmpeg import check_libass_harfbuzz, require_ffmpeg


@pytest.mark.integration
def test_ffmpeg_reports_libass_harfbuzz_support() -> None:
    if shutil.which("ffmpeg") is None:
        pytest.skip("FFmpeg is not installed")
    executable = require_ffmpeg()
    supported, error = check_libass_harfbuzz(executable)
    assert supported, error
