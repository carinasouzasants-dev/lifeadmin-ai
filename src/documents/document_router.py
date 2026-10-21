from typing import Any

from src.documents.pdf_reader import read_pdf_file
from src.documents.spreadsheet_reader import (
    read_csv_file,
    read_excel_file,
)
from src.documents.text_reader import read_text_file


def read_document(file: Any):
    """
    Read an uploaded document using the appropriate reader.
    """

    filename = file.name.lower()

    if filename.endswith(".txt"):
        return read_text_file(file)

    if filename.endswith(".pdf"):
        return read_pdf_file(file)

    if filename.endswith(".csv"):
        return read_csv_file(file)

    if filename.endswith(".xlsx"):
        return read_excel_file(file)

    raise ValueError(
        f"Unsupported file type: {filename}"
    )