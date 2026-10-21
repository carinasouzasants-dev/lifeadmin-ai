import hashlib
import re
import unicodedata
from datetime import date, datetime

import pandas as pd

from src.config import MAX_TASKS_PER_DOCUMENT
from src.tasks.models import CONFIRMED, PROPOSED, TASK_STATUSES, Task

DATE_PATTERN = re.compile(
    r"\b(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}-\d{1,2}-\d{4})\b"
)
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
DEADLINE_HINTS = (
    "venc",
    "prazo",
    "deadline",
    "due",
    "validade",
    "expir",
    "pagament",
    "pagar",
)


def propose_tasks(documents: list[dict]) -> list[dict[str, str]]:
    """Find deadline language in sources and return unconfirmed suggestions."""

    suggestions: list[dict[str, str]] = []

    for document in documents:
        name = str(document.get("name", "source"))
        content = document.get("content")
        found = (
            _from_dataframe(name, content)
            if isinstance(content, pd.DataFrame)
            else _from_text(name, str(content or ""))
        )
        suggestions.extend(found[:MAX_TASKS_PER_DOCUMENT])

    return suggestions


def sync_tasks(
    documents: list[dict],
    existing: list[dict],
) -> list[dict]:
    """Add new suggestions without resurrecting a dismissed or confirmed task."""

    known = {task["id"]: task for task in existing}
    ordered = list(existing)

    for suggestion in propose_tasks(documents):
        if suggestion["id"] in known:
            continue

        ordered.append(suggestion)
        known[suggestion["id"]] = suggestion

    return ordered


def set_task_status(
    tasks: list[dict],
    task_id: str,
    status: str,
) -> list[dict]:
    """Return a new task list with one status changed."""

    if status not in TASK_STATUSES:
        raise ValueError(f"Unknown task status: {status}")

    updated = []

    for task in tasks:
        if task["id"] == task_id:
            updated.append({**task, "status": status})
        else:
            updated.append(task)

    return updated


def pending_tasks(tasks: list[dict]) -> list[dict]:
    return [task for task in tasks if task.get("status") == PROPOSED]


def confirmed_tasks(tasks: list[dict]) -> list[dict]:
    return [task for task in tasks if task.get("status") == CONFIRMED]


def _from_text(source_name: str, text: str) -> list[dict[str, str]]:
    lines = text.splitlines()
    found: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for index, _line in enumerate(lines):
        window = " ".join(part.strip() for part in lines[index:index + 2] if part.strip())

        if not window or not _has_deadline_signal(window):
            continue

        for due_date in _dates_in(window):
            key = (source_name, due_date)

            if key in seen:
                continue

            seen.add(key)
            found.append(
                _task(
                    source_name=source_name,
                    title=f"Prazo em {due_date}",
                    due_date=due_date,
                    evidence=_shorten(window),
                )
            )

    return found


def _from_dataframe(source_name: str, frame: pd.DataFrame) -> list[dict[str, str]]:
    deadline_columns = [
        column
        for column in frame.columns
        if _has_deadline_signal(str(column))
    ]

    if not deadline_columns:
        return []

    deadline_column = deadline_columns[0]
    found: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()

    for _, row in frame.iterrows():
        due_date = _normalize_date(row[deadline_column])

        if due_date is None:
            continue

        label = _row_label(row, deadline_column)
        title = f"{label} · {due_date}" if label else f"Prazo em {due_date}"
        key = (source_name, due_date, title)

        if key in seen:
            continue

        seen.add(key)
        evidence = "; ".join(
            f"{column}={_cell_text(row[column])}"
            for column in frame.columns
        )
        found.append(
            _task(
                source_name=source_name,
                title=title,
                due_date=due_date,
                evidence=_shorten(evidence),
            )
        )

    return found


def _task(
    source_name: str,
    title: str,
    due_date: str,
    evidence: str,
) -> dict[str, str]:
    task = Task(
        id=_task_id(source_name, due_date, title),
        title=title,
        due_date=due_date,
        source_name=source_name,
        evidence=evidence,
        status=PROPOSED,
    )
    return task.as_record()


def _task_id(source_name: str, due_date: str, title: str) -> str:
    payload = f"{source_name}|{due_date}|{title.strip().casefold()}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _row_label(row: pd.Series, deadline_column: object) -> str:
    for column, value in row.items():
        if column == deadline_column or _normalize_date(value):
            continue

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            continue

        text = str(value).strip()

        if text and text.lower() not in {"nan", "none"}:
            return text[:60]

    return ""


def _dates_in(text: str) -> list[str]:
    found: list[str] = []

    for match in DATE_PATTERN.finditer(text):
        normalized = _parse_date_token(match.group(1))

        if normalized and normalized not in found:
            found.append(normalized)

    return found


def _normalize_date(value: object) -> str | None:
    if value is None:
        return None

    try:
        if pd.isna(value):
            return None
    except TypeError:
        pass

    if isinstance(value, datetime):
        return value.strftime("%d/%m/%Y")

    if isinstance(value, date):
        return value.strftime("%d/%m/%Y")

    text = str(value).strip()

    if not text or text.lower() in {"nat", "nan", "none"}:
        return None

    parsed = _parse_date_token(text[:10])

    if parsed:
        return parsed

    match = DATE_PATTERN.search(text)

    if not match:
        return None

    return _parse_date_token(match.group(1))


def _parse_date_token(token: str) -> str | None:
    for pattern in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(token, pattern).strftime("%d/%m/%Y")
        except ValueError:
            continue

    return None


def _has_deadline_signal(text: str) -> bool:
    folded = _fold(text)

    for token in TOKEN_PATTERN.findall(folded):
        for hint in DEADLINE_HINTS:
            if token == hint or token.startswith(hint):
                return True

    return False


def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    )


def _cell_text(value: object) -> str:
    if isinstance(value, bool) or not isinstance(value, float):
        return str(value)

    rounded = round(value, 2)

    if rounded.is_integer():
        return str(int(rounded))

    return f"{rounded:.2f}"


def _shorten(text: str, limit: int = 240) -> str:
    compact = " ".join(text.split())

    if len(compact) <= limit:
        return compact

    return compact[: limit - 1].rstrip() + "…"
