from pathlib import Path

import pytest
from typer.testing import CliRunner

from qrgen import _is_phone, _make_mecard, _path_for, _sanitize_filename, app

runner = CliRunner()


class TestIsPhone:
    def test_starts_with_plus(self):
        assert _is_phone("+15551234567") is True

    def test_digits_only(self):
        assert _is_phone("15551234567") is True

    def test_with_dashes(self):
        assert _is_phone("555-123-4567") is True

    def test_with_spaces(self):
        assert _is_phone("555 123 4567") is True

    def test_with_parentheses(self):
        assert _is_phone("(555) 123-4567") is True

    def test_url_is_not_phone(self):
        assert _is_phone("https://example.com") is False

    def test_short_text_is_not_phone(self):
        assert _is_phone("hello") is False

    def test_whitespace_stripped(self):
        assert _is_phone("  +15551234567  ") is True


class TestMakeMecard:
    def test_basic(self):
        assert _make_mecard("John Doe", "+15551234567") == (
            "MECARD:N:John Doe;TEL:+15551234567;;"
        )

    def test_strips_tel_prefix(self):
        assert _make_mecard("Jane", "tel:+15551234567") == (
            "MECARD:N:Jane;TEL:+15551234567;;"
        )


class TestSanitizeFilename:
    def test_basic(self):
        assert _sanitize_filename("hello") == "hello"

    def test_special_chars_replaced(self):
        assert _sanitize_filename("https://example.com") == "https___example.com"

    def test_truncated_to_64(self):
        long = "a" * 100
        result = _sanitize_filename(long)
        assert len(result) == 64
        assert result == "a" * 64

    def test_fallback_on_empty(self):
        assert _sanitize_filename("___") == "qr"


class TestPathFor:
    def test_explicit_path(self):
        assert _path_for("anything", "out.png") == Path("out.png")

    def test_auto_derived(self):
        assert _path_for("hello", None) == Path("hello.png")

    def test_auto_sanitizes(self):
        assert _path_for("https://x.com", None) == Path("https___x.com.png")


class TestCli:
    def test_generates_png(self, tmp_path: Path):
        out = tmp_path / "test.png"
        result = runner.invoke(app, ["https://example.com", "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()
        assert out.stat().st_size > 0

    def test_phone_number(self, tmp_path: Path):
        out = tmp_path / "phone.png"
        result = runner.invoke(app, ["+15551234567", "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()

    def test_mecard(self, tmp_path: Path):
        out = tmp_path / "mecard.png"
        result = runner.invoke(app, ["+15551234567", "-n", "Jane", "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()

    def test_custom_colors(self, tmp_path: Path):
        out = tmp_path / "color.png"
        result = runner.invoke(
            app,
            ["https://example.com", "-o", str(out), "--fill-color", "blue", "--back-color", "white"],
        )
        assert result.exit_code == 0
        assert out.exists()

    def test_custom_box_size(self, tmp_path: Path):
        out = tmp_path / "size.png"
        result = runner.invoke(app, ["https://example.com", "-o", str(out), "--box-size", "20"])
        assert result.exit_code == 0
        assert out.exists()

    def test_interactive_prompt(self, tmp_path: Path):
        out = tmp_path / "interactive.png"
        result = runner.invoke(app, ["-o", str(out)], input="https://example.com\n")
        assert result.exit_code == 0
        assert out.exists()

    def test_empty_input_fails(self):
        result = runner.invoke(app, [""])
        assert result.exit_code != 0

    def test_invalid_ec_level_fails(self):
        result = runner.invoke(app, ["https://example.com", "--ec", "X"])
        assert result.exit_code != 0
        assert "Invalid" in result.stderr
