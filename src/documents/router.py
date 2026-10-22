from pathlib import Path
from typing import Any

import pandas as pd

from src.documents.readers.pdf_reader import read_pdf_file
from src.documents.readers.spreadsheet_reader import (
    read_csv_file,
    read_excel_file,
)
from src.documents.readers.text_reader import read_text_file

SUPPORTED_EXTENSIONS = ("txt", "pdf", "csv", "xlsx")

_READERS = {
    ".txt": read_text_file,
    ".pdf": read_pdf_file,
    ".csv": read_csv_file,
    ".xlsx": read_excel_file,
}

def read_document(file: Any) -> str | pd.DataFrame:
    # A extensão escolhe o leitor. Quem chama não precisa saber qual é.
    filename = file.name.lower()
    reader = _READERS.get(Path(filename).suffix)

    if reader is None:
        raise ValueError(f"Tipo de arquivo não suportado: {filename}")

    return reader(file)
