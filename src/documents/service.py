from typing import Any

import pandas as pd

from src.config import MAX_UPLOAD_BYTES
from src.documents.router import read_document


class DocumentIngestionError(Exception):
    """Raised when an upload cannot be used as a source."""


def ingest_file(file: Any) -> dict[str, Any]:
    """Read one upload and describe anything the user should know about it."""

    name = str(getattr(file, "name", "document"))
    _ensure_within_size_limit(file, name)

    try:
        content = read_document(file)
    except ValueError as error:
        raise DocumentIngestionError(str(error)) from error
    except DocumentIngestionError:
        raise
    except Exception as error:
        raise DocumentIngestionError(
            f"The file could not be read. Check that {name} is a valid file."
        ) from error

    return {
        "name": name,
        "type": _extension(name),
        "content": content,
        "warning": _warning_for(name, content),
    }


def content_to_text(content: object) -> str:
    """Convert stored document content into plain text for display."""

    if isinstance(content, pd.DataFrame):
        return content.to_string(index=False)

    return str(content)


def is_dataset(document: dict[str, Any]) -> bool:
    """Return whether a stored document is a table."""

    return document.get("type") in {"CSV", "XLSX"} and isinstance(
        document.get("content"),
        pd.DataFrame,
    )


def _ensure_within_size_limit(file: Any, name: str) -> None:
    size = _file_size(file)

    if size is None or size <= MAX_UPLOAD_BYTES:
        return

    limit_mb = MAX_UPLOAD_BYTES // (1024 * 1024)
    raise DocumentIngestionError(
        f"{name} exceeds the {limit_mb} MB limit."
    )


def _file_size(file: Any) -> int | None:
    size = getattr(file, "size", None)

    if isinstance(size, int):
        return size

    if hasattr(file, "getvalue"):
        return len(file.getvalue())

    return None


def _warning_for(name: str, content: object) -> str | None:
    extension = _extension(name)

    if isinstance(content, pd.DataFrame):
        if content.empty:
            return "This dataset has no rows."
        return None

    if str(content).strip():
        return None

    if extension == "PDF":
        return (
            "No extractable text. This PDF may be scanned and need OCR."
        )

    return "This file has no text content."


def _extension(name: str) -> str:
    if "." not in name:
        return name.upper()

    return name.rsplit(".", 1)[-1].upper()
