import re
import unicodedata

import pandas as pd

from src.data.models import CategoryTotal, DatasetSummary, NumericSummary

IDENTIFIER_COLUMNS = frozenset({"id", "codigo", "code", "index", "idx"})

BREAKDOWN_LIMIT = 5

# Linha que já é a soma das outras. "Total Pass" não entra: o nome precisa ser só isso.
TOTAL_LABEL = re.compile(r"(sub[ -]?)?(total|totais)( geral| final)?|soma( total)?")

def summarize_dataframe(frame: pd.DataFrame) -> DatasetSummary:
    # A soma é calculada aqui, não pelo modelo.
    column_names = tuple(str(column) for column in frame.columns)
    row_count = int(len(frame))
    frame, total_rows_ignored = _without_total_rows(frame)
    numeric = tuple(_numeric_summaries(frame))
    value_column = numeric[0].column if numeric else None
    category_column = _first_text_column(frame, skip={value_column} if value_column else set())
    breakdown: tuple[CategoryTotal, ...] = ()

    if value_column and category_column:
        breakdown = tuple(
            _category_totals(frame, category_column, value_column)
        )

    return DatasetSummary(
        row_count=row_count,
        column_names=column_names,
        numeric=numeric,
        breakdown=breakdown,
        breakdown_value_column=value_column,
        breakdown_category_column=category_column,
        total_rows_ignored=total_rows_ignored,
    )

def render_profile(
    summary: DatasetSummary,
    excerpt_row_limit: int | None = None,
) -> str:

    columns = ", ".join(summary.column_names) if summary.column_names else "(nenhuma)"
    lines = [
        "Calculado pelo aplicativo sobre a planilha inteira.",
        f"Linhas: {summary.row_count}",
        f"Colunas: {columns}",
    ]

    if excerpt_row_limit is not None and summary.row_count > excerpt_row_limit:
        lines.append(
            "O trecho da tabela enviado com este perfil está limitado às "
            f"primeiras {excerpt_row_limit} linhas. Os números abaixo usam todas as linhas."
        )

    if summary.total_rows_ignored:
        lines.append(
            f"{describe_total_rows(summary.total_rows_ignored)}, "
            "para não contar o mesmo valor duas vezes."
        )

    for column in summary.numeric:
        lines.append(
            f"Coluna numérica {column.column}: "
            f"quantidade={column.count}; "
            f"soma={format_number(column.total)}; "
            f"média={format_number(column.mean)}; "
            f"mínimo={format_number(column.minimum)}; "
            f"máximo={format_number(column.maximum)}"
        )

    if summary.breakdown and summary.breakdown_category_column and summary.breakdown_value_column:
        lines.append(
            f"Maiores {summary.breakdown_category_column} por "
            f"{summary.breakdown_value_column}:"
        )

        for item in summary.breakdown:
            lines.append(f"- {item.category}: {format_number(item.total)}")

    if not summary.numeric:
        lines.append("Esta planilha não tem colunas numéricas para somar.")

    return "\n".join(lines)

def describe_total_rows(count: int) -> str:
    if count == 1:
        return "1 linha de total ficou fora da soma"

    return f"{count} linhas de total ficaram fora da soma"

def format_number(value: float) -> str:
    # Arredonda para a soma não aparecer como 530.099999.
    rounded = round(float(value), 2)

    if rounded.is_integer():
        return str(int(rounded))

    return f"{rounded:.2f}"

def _numeric_summaries(frame: pd.DataFrame) -> list[NumericSummary]:
    summaries: list[NumericSummary] = []

    for column in frame.columns:
        series = frame[column]

        # Coluna de id é código, não valor para somar.
        if _is_identifier(str(column)):
            continue

        if pd.api.types.is_bool_dtype(series):
            continue

        if not pd.api.types.is_numeric_dtype(series):
            continue

        values = series.dropna()

        if values.empty:
            continue

        summaries.append(
            NumericSummary(
                column=str(column),
                count=int(values.count()),
                total=float(values.sum()),
                mean=float(values.mean()),
                minimum=float(values.min()),
                maximum=float(values.max()),
            )
        )

    return summaries

def _is_identifier(column: str) -> bool:
    return _fold(column) in IDENTIFIER_COLUMNS

def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    )

def _without_total_rows(frame: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    if frame.empty:
        return frame, 0

    # O rótulo vale na primeira célula preenchida. "Total" numa coluna do meio é categoria.
    first_filled = frame.astype(object).bfill(axis=1).iloc[:, 0]
    is_total = first_filled.map(_is_total_label).astype(bool)
    ignored = int(is_total.sum())

    # Planilha que só tem a linha de total continua com o número dela.
    if not ignored or ignored == len(frame):
        return frame, 0

    return frame[~is_total], ignored

def _is_total_label(value: object) -> bool:
    if not isinstance(value, str):
        return False

    return bool(TOTAL_LABEL.fullmatch(_fold(value).strip(" :.")))

def _first_text_column(frame: pd.DataFrame, skip: set[str]) -> str | None:
    for column in frame.columns:
        name = str(column)

        if name in skip:
            continue

        series = frame[column]

        if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            return name

    return None

def _category_totals(
    frame: pd.DataFrame,
    category_column: str,
    value_column: str,
) -> list[CategoryTotal]:
    grouped = (
        frame.dropna(subset=[category_column, value_column])
        .groupby(category_column, dropna=True)[value_column]
        .sum()
        .sort_values(ascending=False)
        .head(BREAKDOWN_LIMIT)
    )

    return [
        CategoryTotal(category=str(category), total=float(total))
        for category, total in grouped.items()
    ]
