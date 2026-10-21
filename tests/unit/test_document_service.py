import pytest
from reportlab.pdfgen import canvas

from src.documents.service import DocumentIngestionError, ingest_file
from tests.support import FakeUploadedFile


def test_blank_pdf_warns_that_ocr_may_be_needed(tmp_path):
    pdf_path = tmp_path / "blank.pdf"
    pdf = canvas.Canvas(str(pdf_path))
    pdf.showPage()
    pdf.save()

    with open(pdf_path, "rb") as file:
        document = ingest_file(FakeUploadedFile(file.read(), "blank.pdf"))

    assert document["type"] == "PDF"
    assert document["warning"] is not None
    assert "OCR" in document["warning"]


def test_invalid_pdf_fails_with_a_clear_error():
    with pytest.raises(DocumentIngestionError, match="could not be read"):
        ingest_file(FakeUploadedFile(b"not a pdf", "broken.pdf"))


def test_oversized_upload_is_rejected_before_parsing():
    class LargeFile:
        name = "large.pdf"
        size = 11 * 1024 * 1024

    with pytest.raises(DocumentIngestionError, match="10 MB"):
        ingest_file(LargeFile())


def test_unsupported_upload_keeps_the_router_message():
    with pytest.raises(DocumentIngestionError, match="Unsupported file type"):
        ingest_file(FakeUploadedFile(b"nope", "notas.docx"))
