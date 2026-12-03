import io

from rich.console import Console

from docling_serve.__main__ import _startup_message


def test_startup_message_keeps_rocket_on_utf8_console():
    assert (
        _startup_message("production", "utf-8")
        == "Starting production server \U0001f680"
    )


def test_startup_message_drops_rocket_on_legacy_windows_console():
    assert _startup_message("development", "cp1252") == "Starting development server"


def test_startup_message_prints_on_cp1252_stream():
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="cp1252")
    console = Console(file=stream, force_terminal=False)
    console.print(_startup_message("production", console.encoding))
    stream.flush()
    assert raw.getvalue().decode("cp1252").strip() == "Starting production server"
