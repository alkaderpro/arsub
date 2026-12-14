# arsub

[![CI](https://github.com/alkaderpro/arsub/actions/workflows/ci.yml/badge.svg)](https://github.com/alkaderpro/arsub/actions/workflows/ci.yml)

`arsub` is a Python 3.10+ CLI for creators who need correctly shaped Arabic
right-to-left subtitles burned into video. It converts SRT to ASS and renders
with FFmpeg/libass, preserving diacritics and mixed Arabic, English, and digits.

![Arabic RTL subtitles burned into a video with arsub](docs/assets/arsub-demo.png)

## Install

```bash
pip install -e ".[dev]"
```

Install FFmpeg with libass and HarfBuzz:

- Ubuntu: `sudo apt-get install -y ffmpeg`
- macOS: `brew install ffmpeg`

## Burn subtitles

```bash
arsub burn video.mp4 subs.srt -o out.mp4
```

Choose a font, size, and vertical position:

```bash
arsub burn video.mp4 subs.srt -o out.mp4 \
  --font "Noto Naskh Arabic" --font-size 52 --position bottom
```

Export just the first five seconds to check the appearance:

```bash
arsub burn video.mp4 subs.srt -o preview.mp4 --preview
```

For legacy Arabic subtitle encodings, pass `--encoding windows-1256`.
`--position` accepts `top`, `center`, or `bottom`; font sizes range from 12 to
200. The output is H.264 video with the original audio stream copied.

## Troubleshooting

- **FFmpeg missing:** install FFmpeg and make sure `ffmpeg` is on `PATH`.
- **libass/HarfBuzz unavailable:** install an FFmpeg build with the `ass` filter,
  libass, and HarfBuzz. arsub performs a short capability probe before rendering.
- **Font not found:** install Cairo or Noto Naskh Arabic and select it with
  `--font`; a fallback warning is displayed when fontconfig is available.
- **Subtitle decoding error:** pass the file's actual codec with `--encoding`.
- **No output or invalid cues:** check that the SRT has valid timestamps and
  non-empty subtitle text.

## Example and preview media

See [docs/examples.md](docs/examples.md) for complete CLI examples. Add an
optional before/after GIF at `docs/assets/arsub-before-after.gif`.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and test instructions.
MIT licensed; see [LICENSE](LICENSE).
