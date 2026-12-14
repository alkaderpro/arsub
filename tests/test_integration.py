import platform
import shutil

import pytest

from arsub.ffmpeg import check_libass_harfbuzz, require_ffmpeg


@pytest.mark.integration
def test_ffmpeg_reports_libass_harfbuzz_support() -> None:
    if shutil.which("ffmpeg") is None:
        pytest.skip("FFmpeg is not installed")
    executable = require_ffmpeg()
    supported, error = check_libass_harfbuzz(executable)
    if not supported and platform.system() == "Darwin":
        # macOS runner images ship an FFmpeg build without libass, which is an
        # environment limit rather than a defect in arsub.
        pytest.skip(f"FFmpeg on this macOS runner has no ASS filter: {error}")
    assert supported, error
