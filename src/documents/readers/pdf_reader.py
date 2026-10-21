from typing import BinaryIO

from pypdf import PdfReader


def read_pdf_file(file: BinaryIO) -> str:
    """Extract text from a PDF file.

    A scanned PDF can return an empty string. The caller decides how to warn
    the user. This reader does not run OCR.
    """

    file.seek(0)
    reader = PdfReader(file)
    pages: list[str] = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages)
