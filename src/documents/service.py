from typing import Any

import pandas as pd

from src.config import MAX_UPLOAD_BYTES
from src.documents.router import read_document

class DocumentIngestionError(Exception):
    pass


def ingest_file(file: Any) -> dict[str, Any]:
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
            f"Não foi possível ler o arquivo. Confira se {name} é um arquivo válido."
        ) from error

    return {
        "name": name,
        "type": _extension(name),
        "content": content,
        "warning": _warning_for(name, content),
    }

def content_to_text(content: object) -> str:
    if isinstance(content, pd.DataFrame):
        return content.to_string(index=False)

    return str(content)

def is_dataset(document: dict[str, Any]) -> bool:
    return document.get("type") in {"CSV", "XLSX"} and isinstance(
        document.get("content"),
        pd.DataFrame,
    )

def _ensure_within_size_limit(file: Any, name: str) -> None:
    # Para um arquivo grande antes de tentar ler.
    size = _file_size(file)

    if size is None or size <= MAX_UPLOAD_BYTES:
        return

    limit_mb = MAX_UPLOAD_BYTES // (1024 * 1024)
    raise DocumentIngestionError(
        f"{name} passa do limite de {limit_mb} MB."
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
            return "Esta planilha não tem linhas."
        return " ".join(content.attrs.get("warnings", [])) or None

    if str(content).strip():
        return None

    # PDF sem texto geralmente é página escaneada.
    if extension == "PDF":
        return (
            "Não há texto legível. Este PDF pode estar escaneado e precisar de OCR."
        )

    return "Este arquivo não tem texto."

def _extension(name: str) -> str:
    if "." not in name:
        return name.upper()

    return name.rsplit(".", 1)[-1].upper()
