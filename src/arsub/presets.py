"""Font and subtitle preset helpers."""

from __future__ import annotations

import shutil
import subprocess

FONT_CANDIDATES = (
    "Noto Naskh Arabic",
    "Cairo",
    "DejaVu Sans",
)


def resolve_font(requested: str | None) -> tuple[str, str | None]:
    """Resolve a font name and return an optional warning."""

    if requested:
        if shutil.which("fc-match"):
            result = subprocess.run(
                ["fc-match", "-f", "%{family}", requested],
                capture_output=True,
                text=True,
                check=False,
            )
            matched = result.stdout.strip()
            if matched and requested.lower() not in matched.lower():
                warning = f"Font '{requested}' was not matched; FFmpeg may fall back."
                return requested, warning
        return requested, None

    for candidate in FONT_CANDIDATES:
        if shutil.which("fc-match"):
            result = subprocess.run(
                ["fc-match", "-f", "%{family}", candidate],
                capture_output=True,
                text=True,
                check=False,
            )
            matched = result.stdout.strip()
            if candidate.lower() in matched.lower():
                return candidate, None
    return "DejaVu Sans", (
        "No Arabic font was matched. Install Noto Naskh Arabic or Cairo "
        "and use --font to select it."
    )
