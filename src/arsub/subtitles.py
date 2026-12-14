"""SRT parsing and ASS subtitle generation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

CONTROL_CHARS = frozenset(
    chr(code) for code in range(0x00, 0x20) if chr(code) not in ("\t", "\n", "\r")
) | {
    "\u061c",
    "\u200e",
    "\u200f",
    "\u202a",
    "\u202b",
    "\u202c",
    "\u202d",
    "\u202e",
    "\u2066",
    "\u2067",
    "\u2068",
    "\u2069",
}
TIME_PATTERN = re.compile(
    r"^\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*"
    r"(\d{1,2}:\d{2}:\d{2}[,.]\d{3})(?:\s+.*)?$"
)
HTML_TAG_PATTERN = re.compile(r"</?[^>]+>")


@dataclass(frozen=True)
class SubtitleCue:
    """One subtitle cue."""

    start: str
    end: str
    text: str


def clean_text(text: str) -> str:
    """Normalize whitespace and remove unwanted control characters."""

    lines = []
    for line in text.splitlines():
        line = HTML_TAG_PATTERN.sub("", line)
        line = "".join(char for char in line if char not in CONTROL_CHARS)
        line = re.sub(r"[^\S\r\n]+", " ", line).strip()
        if line:
            lines.append(line)
    return r"\N".join(lines)


def parse_srt(path: Path, encoding: str = "utf-8") -> list[SubtitleCue]:
    """Parse an SRT file while preserving Arabic combining marks."""

    content = path.read_text(encoding=encoding)
    content = content.replace("\r\n", "\n").replace("\r", "\n").strip()
    cues: list[SubtitleCue] = []
    for block in re.split(r"\n\s*\n", content):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        time_index = 0
        if len(lines) >= 2 and lines[0].isdigit():
            time_index = 1
        if time_index >= len(lines):
            continue
        match = TIME_PATTERN.match(lines[time_index])
        if not match:
            continue
        text = clean_text("\n".join(lines[time_index + 1 :]))
        if text:
            cues.append(SubtitleCue(match.group(1), match.group(2), text))
    return cues


def ass_timestamp(timestamp: str) -> str:
    """Convert SRT timestamp to ASS centiseconds."""

    normalized = timestamp.replace(",", ".")
    hours, minutes, seconds = normalized.split(":")
    whole, fraction = seconds.split(".")
    total_centiseconds = (
        int(hours) * 360000
        + int(minutes) * 6000
        + int(whole) * 100
        + int(fraction.ljust(3, "0")[:3]) // 10
    )
    hh = total_centiseconds // 360000
    remainder = total_centiseconds % 360000
    mm = remainder // 6000
    remainder %= 6000
    ss = remainder // 100
    cs = remainder % 100
    return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"


def generate_ass(
    cues: list[SubtitleCue],
    font_name: str = "Noto Naskh Arabic",
    font_size: int = 52,
    position: str = "bottom",
) -> str:
    """Generate a UTF-8 ASS document with centered, outlined Arabic subtitles."""

    alignments = {"bottom": 2, "center": 5, "top": 8}
    if position not in alignments:
        raise ValueError(f"Unsupported subtitle position: {position}")
    if not 12 <= font_size <= 200:
        raise ValueError("Font size must be between 12 and 200.")
    if not font_name or any(char in font_name for char in ",\r\n"):
        raise ValueError("Font name must not be empty or contain commas/newlines.")

    alignment = alignments[position]
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1920\n"
        "PlayResY: 1080\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n"
        "YCbCr Matrix: TV.709\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{font_name},{font_size},&H00FFFFFF,&H000000FF,"
        f"&H002B2B2B,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,{alignment},"
        "70,70,35,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
        "Effect, Text\n"
    )
    events = []
    for cue in cues:
        events.append(
            "Dialogue: 0,"
            f"{ass_timestamp(cue.start)},{ass_timestamp(cue.end)},"
            f"Default,,0000,0000,0000,,{cue.text}"
        )
    return header + "\n".join(events) + "\n"
