from io import BytesIO

from src.documents.readers.text_reader import read_text_file


def test_read_text_file():
    content = "LifeAdmin AI\nValor: R$ 342,80"
    result = read_text_file(BytesIO(content.encode("utf-8")))

    assert result == content


def test_read_text_file_falls_back_to_latin_1():
    content = "Conta: ação"
    result = read_text_file(BytesIO(content.encode("latin-1")))

    assert result == content
