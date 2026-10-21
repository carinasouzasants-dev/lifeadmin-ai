from io import BytesIO

from reportlab.pdfgen import canvas

from src.documents.readers.pdf_reader import read_pdf_file


def test_read_pdf_file_extracts_text(tmp_path):
    pdf_path = tmp_path / "teste.pdf"
    pdf = canvas.Canvas(str(pdf_path))
    pdf.drawString(100, 750, "LifeAdmin AI")
    pdf.drawString(100, 730, "Conta de energia: R$ 342,80")
    pdf.drawString(100, 710, "Vencimento: 25/10/2026")
    pdf.save()

    with open(pdf_path, "rb") as file:
        result = read_pdf_file(BytesIO(file.read()))

    assert "LifeAdmin AI" in result
    assert "Conta de energia" in result
    assert "342,80" in result
    assert "25/10/2026" in result
