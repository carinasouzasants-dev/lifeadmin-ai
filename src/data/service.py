import unicodedata

import pandas as pd

from src.data.models import CategoryTotal, DatasetSummary, NumericSummary

IDENTIFIER_COLUMNS = frozenset({"id", "codigo", "code", "index", "idx"})

BREAKDOWN_LIMIT = 5


def summarize_dataframe(frame: pd.DataFrame) -> DatasetSummary:
    """Summarize a table with pandas. No model is involved."""

    column_names = tuple(str(column) for column in frame.columns)
    numeric = tuple(_numeric_summaries(frame))
    value_column = numeric[0].column if numeric else None
    category_column = _first_text_column(frame, skip={value_column} if value_column else set())
    breakdown: tuple[CategoryTotal, ...] = ()

    if value_column and category_column:
        breakdown = tuple(
            _category_totals(frame, category_column, value_column)
        )

    return DatasetSummary(
        row_count=int(len(frame)),
        column_names=column_names,
        numeric=numeric,
        breakdown=breakdown,
        breakdown_value_column=value_column,
        breakdown_category_column=category_column,
    )


def render_profile(
    summary: DatasetSummary,
    excerpt_row_limit: int | None = None,
) -> str:
    """Render a profile that can be quoted as calculated evidence."""

    columns = ", ".join(summary.column_names) if summary.column_names else "(none)"
    lines = [
        "Calculated by the application over the full dataset.",
        f"Rows: {summary.row_count}",
        f"Columns: {columns}",
    ]

    if excerpt_row_limit is not None and summary.row_count > excerpt_row_limit:
        lines.append(
            "The table excerpt sent with this profile is limited to the "
            f"first {excerpt_row_limit} rows. The figures below use every row."
        )

    for column in summary.numeric:
        lines.append(
            f"Numeric column {column.column}: "
            f"count={column.count}; "
            f"sum={format_number(column.total)}; "
            f"mean={format_number(column.mean)}; "
            f"min={format_number(column.minimum)}; "
            f"max={format_number(column.maximum)}"
        )

    if summary.breakdown and summary.breakdown_category_column and summary.breakdown_value_column:
        lines.append(
            f"Top {summary.breakdown_category_column} by "
            f"{summary.breakdown_value_column}:"
        )

        for item in summary.breakdown:
            lines.append(f"- {item.category}: {format_number(item.total)}")

    if not summary.numeric:
        lines.append("This dataset has no numeric columns to aggregate.")

    return "\n".join(lines)


def format_number(value: float) -> str:
    """Format a calculated number without binary-float noise."""

    rounded = round(float(value), 2)

    if rounded.is_integer():
        return str(int(rounded))

    return f"{rounded:.2f}"


def _numeric_summaries(frame: pd.DataFrame) -> list[NumericSummary]:
    summaries: list[NumericSummary] = []

    for column in frame.columns:
        series = frame[column]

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
    folded = unicodedata.normalize("NFKD", column.casefold())
    folded = "".join(
        character
        for character in folded
        if not unicodedata.combining(character)
    )
    return folded in IDENTIFIER_COLUMNS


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
