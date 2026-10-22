from typing import BinaryIO

def read_text_file(file: BinaryIO) -> str:
    # Tenta UTF-8 primeiro. Se falhar, abre como Latin-1.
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
