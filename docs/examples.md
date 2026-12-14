# Examples

## Standard Arabic subtitle burn

```bash
arsub burn input.mp4 subtitles.srt -o output.mp4
```

Expected output: `output.mp4`, encoded as H.264 with the original audio stream
copied. The default style uses a bold white subtitle with outline and shadow,
centered near the bottom of the frame.

## Mixed Arabic and English with a larger font

```bash
arsub burn input.mp4 subtitles.srt -o output.mp4 \
  --font Cairo --font-size 64 --position center
```

Expected output: the same video with the selected font size and centered
subtitle placement. The text is not manually reversed; libass handles shaping
and bidirectional layout.

## Quick visual check

```bash
arsub burn input.mp4 subtitles.srt -o preview.mp4 --preview
```

Expected output: an MP4 containing the first five seconds only.

## Windows-1256 SRT input

```bash
arsub burn input.mp4 subtitles.srt -o output.mp4 --encoding windows-1256
```

Expected output: the SRT is decoded with the requested encoding before its cues
are written to the temporary UTF-8 ASS file.
