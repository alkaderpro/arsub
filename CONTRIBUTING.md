# Contributing

## Environment

Python 3.10 or newer is required.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Install FFmpeg for integration tests.

## Tests and checks

```bash
pytest -q --cov=arsub
ruff check .
ruff format --check .
mypy src
```

FFmpeg-dependent integration tests skip when FFmpeg is unavailable.

## Commit style

Use Conventional Commits, for example:

- `feat: add ASS subtitle preset`
- `fix: preserve Arabic diacritics`
- `docs: add Arabic usage example`

Open a small pull request that describes what changed and how it was tested.
