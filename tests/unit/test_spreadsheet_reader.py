from io import BytesIO

import pandas as pd
import pytest

from src.documents.readers.spreadsheet_reader import (
    read_csv_file,
    read_excel_file,
)
from tests.support import FakeUploadedFile


def test_read_csv_file():
    csv_content = (
        "categoria,valor\n"
        "energia,342.80\n"
        "internet,99.90\n"
    )
    result = read_csv_file(BytesIO(csv_content.encode("utf-8")))

    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["categoria", "valor"]
    assert len(result) == 2
    assert result.iloc[0]["categoria"] == "energia"
    assert result.iloc[0]["valor"] == 342.80


def test_read_csv_with_semicolon_and_brazilian_decimal():
    csv_content = (
        "categoria;valor\n"
        "energia;342,80\n"
        "internet;99,90\n"
    )
    result = read_csv_file(FakeUploadedFile(csv_content.encode("utf-8"), "gastos.csv"))

    assert list(result.columns) == ["categoria", "valor"]
    assert result.iloc[0]["valor"] == pytest.approx(342.80)
    assert result["valor"].sum() == pytest.approx(442.70)


def test_read_excel_file():
    original = pd.DataFrame(
        {
            "categoria": ["energia", "internet"],
            "valor": [342.80, 99.90],
        }
    )
    excel_buffer = BytesIO()
    original.to_excel(excel_buffer, index=False, engine="openpyxl")
    excel_buffer.seek(0)

    result = read_excel_file(excel_buffer)

    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["categoria", "valor"]
    assert len(result) == 2
    assert result.iloc[0]["categoria"] == "energia"
    assert result.iloc[0]["valor"] == 342.80


def _csv(text: str) -> pd.DataFrame:
    return read_csv_file(BytesIO(text.encode("utf-8")))


def _warnings(frame: pd.DataFrame) -> str:
    return " ".join(frame.attrs.get("warnings", []))


def test_thousands_without_cents_next_to_brazilian_decimals():
    frame = _csv("item;valor\na;100,00\nb;50,00\nc;80,00\nd;110,00\naluguel;1.200\n")

    assert frame["valor"].sum() == pytest.approx(1540)


def test_currency_symbol_does_not_stop_the_sum():
    frame = _csv("item;valor\nluz;R$ 342,80\naluguel;R$ 1.200,00\nestorno;-R$ 42,80\n")

    assert frame["valor"].tolist() == pytest.approx([342.80, 1200, -42.80])


def test_single_currency_cell_is_not_dropped():
    frame = _csv("item;valor\na;100,00\nb;100,00\nc;100,00\nd;100,00\ne;R$ 200,00\n")

    assert frame["valor"].sum() == pytest.approx(600)
    assert _warnings(frame) == ""


def test_column_with_only_dotted_thousands_is_read_as_brazilian_and_warned():
    # "1.200" sozinho é ambíguo. O app lê como 1200 e conta isso para a pessoa.
    frame = _csv("item;valor\naluguel;1.200\ncarro;2.500\n")

    assert frame["valor"].sum() == pytest.approx(3700)
    assert "1.200" in _warnings(frame)


def test_dot_decimals_stay_decimals():
    frame = _csv("item,valor\na,342.80\nb,1.205\nc,0.125\n")

    assert frame["valor"].tolist() == pytest.approx([342.80, 1.205, 0.125])


def test_american_format_with_comma_thousands():
    frame = _csv('item;valor\na;"1,200.50"\nb;"2,000"\n')

    assert frame["valor"].tolist() == pytest.approx([1200.50, 2000])


def test_cell_that_is_not_a_number_is_reported():
    frame = _csv("item;valor\na;100,00\nb;100,00\nc;100,00\nd;100,00\ne;a combinar\n")

    assert frame["valor"].sum() == pytest.approx(400)
    assert "a combinar" in _warnings(frame)


def test_dates_and_whole_numbers_keep_their_type():
    frame = _csv("parcela;vencimento;valor\n1;25/10/2026;10,00\n2;25/11/2026;10,00\n")

    assert pd.api.types.is_integer_dtype(frame["parcela"])
    assert frame["vencimento"].tolist() == ["25/10/2026", "25/11/2026"]


def test_excel_text_cell_mixed_with_numbers():
    buffer = BytesIO()
    pd.DataFrame({"item": list("abcde"), "valor": [100, 100.5, 100, 100, "R$ 1.200,00"]}).to_excel(
        buffer, index=False, engine="openpyxl"
    )

    assert read_excel_file(buffer)["valor"].sum() == pytest.approx(1600.5)
