from typing import BinaryIO

from pypdf import PdfReader


def read_pdf_file(file: BinaryIO) -> str:
    """
    Extract text from a PDF file.
    """

    reader = PdfReader(file)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages)