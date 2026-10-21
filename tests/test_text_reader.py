from io import BytesIO

from src.documents.text_reader import read_text_file


def test_read_text_file():
    content = "LifeAdmin AI\nValor: R$ 342,80"

    file = BytesIO(content.encode("utf-8"))

    result = read_text_file(file)

    assert result == content