import re
from io import BytesIO, StringIO
from typing import BinaryIO

import pandas as pd

# Uma coluna vira número quando pelo menos esta parte das células é número.
NUMERIC_SHARE = 0.8

_EMPTY_MARKS = frozenset({"", "-", "–", "—"})
_NUMBER = re.compile(r"\d[\d.,]*")
_DOT_THOUSANDS = re.compile(r"[1-9]\d{0,2}(?:\.\d{3})+")
_COMMA_THOUSANDS = re.compile(r"[1-9]\d{0,2}(?:,\d{3})+")


def read_csv_file(file: BinaryIO) -> pd.DataFrame:
    # Tem arquivo que separa coluna com ";". A vírgula também pode ser o decimal.
    text = _decode(file)
    separator = ";" if text.count(";") > text.count(",") else ","
    frame = pd.read_csv(StringIO(text), sep=separator)
    # O pandas lê "1.200" como 1,2. O texto original mostra o que estava escrito.
    written = pd.read_csv(StringIO(text), sep=separator, dtype=str)
    return normalize_numeric_columns(frame, written)


def read_excel_file(file: BinaryIO) -> pd.DataFrame:
    file.seek(0)
    frame = pd.read_excel(BytesIO(file.read()))
    return normalize_numeric_columns(frame, frame)


def normalize_numeric_columns(frame: pd.DataFrame, written: pd.DataFrame) -> pd.DataFrame:
    # "R$ 1.200,00" vira 1200.0. O que ficou em dúvida vai em attrs["warnings"].
    converted = frame.copy()
    warnings: list[str] = []

    for column in converted.columns:
        cells = written[column].dropna()
        texts = [
            text
            for text in (_strip_currency(cell) for cell in cells if isinstance(cell, str))
            if text not in _EMPTY_MARKS
        ]

        if not texts:
            continue

        dot_is_thousands = _dot_is_thousands(texts)
        already_numeric = pd.api.types.is_numeric_dtype(frame[column])

        # Coluna que o pandas já leu certo fica como está, inclusive os inteiros.
        if already_numeric and not (
            dot_is_thousands and any(_DOT_THOUSANDS.fullmatch(_unsigned(t)) for t in texts)
        ):
            continue

        parsed = written[column].map(lambda cell: _to_number(cell, dot_is_thousands))
        filled = written[column].map(_is_filled)
        is_number = parsed.notna()

        if is_number.sum() < NUMERIC_SHARE * filled.sum():
            continue

        converted[column] = pd.to_numeric(parsed)
        rejected = written[column][filled & ~is_number]

        if len(rejected):
            warnings.append(_rejected_warning(column, rejected))

        if all(_DOT_THOUSANDS.fullmatch(_unsigned(text)) for text in texts) and not any(
            "R$" in str(cell) for cell in cells
        ):
            example = _unsigned(texts[0])
            warnings.append(
                f"Na coluna {column}, {example} foi lido como "
                f"{example.replace('.', '')} (ponto de milhar)."
            )

    converted.attrs["warnings"] = warnings
    return converted


def _dot_is_thousands(texts: list[str]) -> bool:
    # "1.200" pode ser mil e duzentos ou 1,2. As outras células da coluna decidem.
    # Sem pista nenhuma, vale o jeito brasileiro.
    for text in map(_unsigned, texts):
        if "," in text and text.rfind(",") > text.rfind("."):
            if not _COMMA_THOUSANDS.fullmatch(text):
                return True

    return not any(
        "." in text and text.rfind(".") > text.rfind(",") and not _DOT_THOUSANDS.fullmatch(text)
        for text in map(_unsigned, texts)
    )


def _to_number(cell: object, dot_is_thousands: bool) -> float | None:
    if isinstance(cell, bool) or cell is None:
        return None

    if isinstance(cell, (int, float)):
        return None if pd.isna(cell) else float(cell)

    if not isinstance(cell, str):
        return None

    text = _strip_currency(cell)
    number = _unsigned(text)

    if not _NUMBER.fullmatch(number):
        return None

    thousands, decimal = (".", ",") if dot_is_thousands else (",", ".")
    whole, _, cents = number.partition(decimal)

    # "1.20.0" ou "12.34,5" não é número em nenhum dos dois formatos.
    if thousands in whole and not re.fullmatch(
        rf"\d{{1,3}}(?:{re.escape(thousands)}\d{{3}})+", whole
    ):
        return None

    if cents and not cents.isdigit():
        return None

    value = float(f"{whole.replace(thousands, '')}.{cents or 0}")
    return -value if _is_negative(text) else value


def _strip_currency(text: str) -> str:
    return re.sub(r"R\$|\s", "", text)


def _unsigned(text: str) -> str:
    return text.strip("()+-−")


def _is_negative(text: str) -> bool:
    # "(50,00)" é negativo em planilha de contabilidade.
    return text.startswith(("-", "−")) or (text.startswith("(") and text.endswith(")"))


def _is_filled(cell: object) -> bool:
    if isinstance(cell, str):
        return _strip_currency(cell) not in _EMPTY_MARKS

    return not pd.isna(cell)


def _rejected_warning(column: object, rejected: pd.Series) -> str:
    examples = ", ".join(f"“{str(cell)[:30]}”" for cell in rejected.unique()[:3])

    if len(rejected) == 1:
        return f"Na coluna {column}, 1 célula não é número e ficou fora da soma: {examples}."

    return (
        f"Na coluna {column}, {len(rejected)} células não são números "
        f"e ficaram fora da soma: {examples}."
    )


def _decode(file: BinaryIO) -> str:
    file.seek(0)
    raw = file.read()

    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")
