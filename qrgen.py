#!/usr/bin/env -S uv run
import re
import string
from pathlib import Path

import qrcode
import typer

ERROR_CORRECTION_MAP = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}

app = typer.Typer(
    name="qrgen",
    help="Generate QR code images from URLs or phone numbers.",
)


def _is_phone(text: str) -> bool:
    """Return True if the text looks like a phone number."""
    stripped = text.strip()
    if stripped.startswith("+"):
        return True
    allowed = stripped.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    return allowed.isdigit()


def _make_mecard(name: str, phone: str) -> str:
    """Build a MECARD string for contact QR codes."""
    phone = phone.removeprefix("tel:")
    return f"MECARD:N:{name};TEL:{phone};;"


def _sanitize_filename(text: str) -> str:
    """Turn arbitrary text into a safe filesystem name (max 64 chars)."""
    safe = re.sub(rf"[^{re.escape(string.ascii_letters + string.digits)}._-]", "_", text)
    return safe[:64].strip("_") or "qr"


def _path_for(text: str, output: str | None) -> Path:
    """Determine output path. Use explicit path or auto-derive from input."""
    if output:
        return Path(output)
    sanitized = _sanitize_filename(text)
    return Path(f"{sanitized}.png")


@app.command()
def main(
    data: str = typer.Argument(
        default=None,
        help="URL or phone number to encode. Omit for interactive prompt.",
    ),
    output: str = typer.Option(
        None, "--output", "-o",
        help="Output PNG filename (auto-derived if omitted).",
    ),
    fill_color: str = typer.Option(
        "black", "--fill-color",
        help="Foreground color (name or hex).",
    ),
    back_color: str = typer.Option(
        "white", "--back-color",
        help="Background color (name or hex).",
    ),
    box_size: int = typer.Option(
        10, "--box-size",
        help="Size of each QR module in pixels.",
        min=1,
    ),
    border: int = typer.Option(
        4, "--border",
        help="Border thickness in modules.",
        min=0,
    ),
    name: str = typer.Option(
        None, "--name", "-n",
        help="Contact name for phone numbers (encodes as MECARD/vCard).",
    ),
    error_correction: str = typer.Option(
        "M", "--error-correction", "--ec",
        help="Error correction level (L, M, Q, H).",
        show_choices=True,
    ),
):
    """Generate a QR code image from a URL or phone number."""
    ec = error_correction.upper()
    if ec not in ERROR_CORRECTION_MAP:
        typer.echo(f"Invalid error correction level: {error_correction} (choose L, M, Q, H)", err=True)
        raise typer.Exit(1)

    if data is None:
        data = typer.prompt("Enter a URL or phone number")

    data = data.strip()
    if not data:
        typer.echo("No input provided.", err=True)
        raise typer.Exit(1)

    is_phone = _is_phone(data)
    if is_phone:
        cleaned = data.lstrip("tel:")
        if name:
            display_for_path = name
            data = _make_mecard(name, cleaned)
        else:
            display_for_path = cleaned
            data = f"tel:{cleaned}"
    else:
        display_for_path = data

    out_path = _path_for(display_for_path, output)

    if out_path.exists():
        overwrite = typer.confirm(f"{out_path} already exists. Overwrite?")
        if not overwrite:
            typer.echo("Aborted.", err=True)
            raise typer.Exit(1)

    qr = qrcode.QRCode(
        error_correction=ERROR_CORRECTION_MAP[ec],
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    img.save(out_path)

    typer.echo(f"QR code saved to {out_path}")


if __name__ == "__main__":
    app()
