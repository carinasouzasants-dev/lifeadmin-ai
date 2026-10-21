from typing import BinaryIO


def read_text_file(file: BinaryIO) -> str:
    """Read a text file as a string, preferring UTF-8."""

    raw = _read_bytes(file)

    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _read_bytes(file: BinaryIO) -> bytes:
    if hasattr(file, "getvalue"):
        return file.getvalue()

    file.seek(0)
    return file.read()
