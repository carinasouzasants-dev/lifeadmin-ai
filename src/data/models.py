from dataclasses import dataclass

@dataclass(frozen=True)
class NumericSummary:
    column: str
    count: int
    total: float
    mean: float
    minimum: float
    maximum: float

@dataclass(frozen=True)
class CategoryTotal:
    category: str
    total: float

@dataclass(frozen=True)
class DatasetSummary:
    row_count: int
    column_names: tuple[str, ...]
    numeric: tuple[NumericSummary, ...]
    breakdown: tuple[CategoryTotal, ...]
    breakdown_value_column: str | None
    breakdown_category_column: str | None
    total_rows_ignored: int = 0
