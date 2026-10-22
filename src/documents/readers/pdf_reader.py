from typing import BinaryIO

from pypdf import PdfReader

def read_pdf_file(file: BinaryIO) -> str:
    # Página escaneada costuma voltar vazia. Aqui não tem OCR.
    file.seek(0)
    reader = PdfReader(file)
    pages: list[str] = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages)
