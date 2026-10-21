import re
from io import BytesIO, StringIO
from typing import BinaryIO

import pandas as pd

BRAZILIAN_DECIMAL = re.compile(
    r"^\s*-?\d{1,3}(?:\.\d{3})*,\d+\s*$|^\s*-?\d+,\d+\s*$"
)


def read_csv_file(file: BinaryIO) -> pd.DataFrame:
    """Read a CSV file into a DataFrame.

    The separator is chosen from the file itself. A semicolon file is kept
    intact, and Brazilian decimal commas in text columns become numbers.
    """

    text = _decode(file)
    separator = ";" if text.count(";") > text.count(",") else ","
    frame = pd.read_csv(StringIO(text), sep=separator)
    return normalize_decimal_columns(frame)


def read_excel_file(file: BinaryIO) -> pd.DataFrame:
    """Read the first sheet of an Excel file into a DataFrame."""

    file.seek(0)
    frame = pd.read_excel(BytesIO(file.read()))
    return normalize_decimal_columns(frame)


def normalize_decimal_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert text columns that use a comma as the decimal mark."""

    converted = frame.copy()

    for column in converted.columns:
        series = converted[column]

        if not (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            continue

        sample = series.dropna().astype(str)

        if sample.empty:
            continue

        matches = sample.map(lambda item: bool(BRAZILIAN_DECIMAL.match(item)))

        if matches.mean() < 0.8:
            continue

        parsed = series.map(_parse_brazilian_decimal)
        converted[column] = pd.to_numeric(parsed, errors="coerce")

    return converted


def _decode(file: BinaryIO) -> str:
    file.seek(0)
    raw = file.read()

    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _parse_brazilian_decimal(value: object) -> object:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return value

    text = str(value).strip()

    if not BRAZILIAN_DECIMAL.match(text):
        return value

    normalized = text.replace(".", "").replace(",", ".")

    try:
        return float(normalized)
    except ValueError:
        return value
