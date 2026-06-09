# QR generator

A single Python script that generates QR code PNGs from URLs or phone numbers.

## Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) for dependency management

## Setup

```sh
uv sync
```

This creates a virtual environment and installs all dependencies.

## Usage

```sh
# Generate a QR for a URL
./qrgen.py https://example.com

# Generate a QR for a phone number
./qrgen.py +15551234567

# Generate a contact QR (MECARD) with a name
./qrgen.py +15551234567 --name "Jane Doe"

# Customize colors and size
./qrgen.py https://example.com --fill-color darkblue --back-color lightyellow --box-size 20

# Use hex colors
./qrgen.py https://example.com --fill-color "#1a1a2e" --back-color "#eaeaea"
```

If you run `./qrgen.py` without arguments, it prompts you for input.

All options:

| Flag | Description |
|---|---|
| `data` | URL or phone number (optional, prompts if omitted) |
| `-o, --output` | Output PNG filename (auto-derived if not set) |
| `--fill-color` | QR foreground color (default: black) |
| `--back-color` | QR background color (default: white) |
| `--box-size` | Size of each QR module in pixels (default: 10) |
| `--border` | Border thickness in modules (default: 4) |
| `-n, --name` | Contact name for phone numbers (encodes as MECARD) |
| `--ec, --error-correction` | Error correction level: L, M, Q, or H (default: M) |

## How it detects phone numbers

Input is treated as a phone number when it starts with `+` or contains only digits, spaces, dashes, and parentheses. Everything else is treated as a URL.

When `--name` is added to a phone number, the QR encodes a MECARD contact card (N + TEL fields). This works natively on iOS Camera and Android Google Lens -- scanning the QR offers to save the contact.
