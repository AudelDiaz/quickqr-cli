# AGENTS.md — QR-generator

Single Python script that generates QR code PNGs from URLs or phone numbers.

## Stack

- **Runtime**: Python ≥3.10, managed via `uv`
- **CLI**: `typer` (v0.12+)
- **QR rendering**: `qrcode[pil]` (v7.4+) — handles image generation and Pillow integration
- **Dep management**: `pyproject.toml` → `uv sync` creates `.venv` + `uv.lock`

## Key commands

| Command | What it does |
|---|---|
| `uv sync` | Create `.venv`, install deps, pin lockfile |
| `uv sync --group dev` | Include dev dependencies (pytest) |
| `./qrgen.py <data>` | Generate QR (shebang uses `uv run` automatically) |
| `uv run qrgen.py` | Same, but explicit |
| `uv run pytest -v` | Run all unit tests |

## Architecture notes

- **Entrypoint**: `qrgen.py` — single file, no package layout
- **Shebang**: `#!/usr/bin/env -S uv run` — scripts are directly executable
- **Phone detection**: Input starting with `+` or containing only `digits`, `-`, `(`, `)`, spaces → phone
- **MECARD mode**: Adding `--name` to a phone number encodes MECARD format (N + TEL fields), widely supported on iOS Camera and Android Google Lens
- **Interactive fallback**: No `data` argument → prompts user (via `typer.prompt`)
- **Output naming**: Auto-derived from input (sanitized, truncated to 64 chars + `.png`). For MECARD, uses the contact name
- **Tests**: 25 unit tests in `tests/` covering helpers and CLI. Run with `uv run pytest -v`
