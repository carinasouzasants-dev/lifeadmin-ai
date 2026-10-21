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
