import pytest

from src.documents.router import read_document
from tests.support import FakeUploadedFile


def test_read_txt_document():
    file = FakeUploadedFile(
        b"LifeAdmin AI\nConta de energia: R$ 342,80",
        "teste.txt",
    )

    result = read_document(file)

    assert "LifeAdmin AI" in result
    assert "342,80" in result


def test_read_csv_document():
    file = FakeUploadedFile(
        b"categoria,valor\nenergia,342.80\ninternet,99.90\n",
        "teste.csv",
    )

    result = read_document(file)

    assert list(result.columns) == ["categoria", "valor"]
    assert len(result) == 2


def test_unsupported_document():
    file = FakeUploadedFile(b"arquivo desconhecido", "teste.docx")

    with pytest.raises(ValueError):
        read_document(file)
