# Changelog

## Unreleased

- Treat a missing HarfBuzz line in FFmpeg's log as a warning instead of a hard
  failure: a successful probe render decides support, which unblocks builds that
  shape Arabic correctly but stay quiet about HarfBuzz (for example macOS bottles).
- Add `arsub burn` to render SRT subtitles as ASS with Arabic RTL-friendly styling.
- Add font, font-size, vertical-position, encoding, and five-second preview options.
- Check FFmpeg, libass, and HarfBuzz capability before rendering.
- Add tests and bilingual usage documentation for Arabic, mixed text, and digits.
