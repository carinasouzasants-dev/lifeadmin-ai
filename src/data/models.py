from dataclasses import dataclass


@dataclass(frozen=True)
class NumericSummary:
    """Figures calculated over one numeric column."""

    column: str
    count: int
    total: float
    mean: float
    minimum: float
    maximum: float


@dataclass(frozen=True)
class CategoryTotal:
    """Sum of a numeric column for one category."""

    category: str
    total: float


@dataclass(frozen=True)
class DatasetSummary:
    """What Python can state about a table without using a model."""

    row_count: int
    column_names: tuple[str, ...]
    numeric: tuple[NumericSummary, ...]
    breakdown: tuple[CategoryTotal, ...]
    breakdown_value_column: str | None
    breakdown_category_column: str | None
