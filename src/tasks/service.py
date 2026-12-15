import hashlib
import re
import unicodedata
from datetime import date, datetime

import pandas as pd

from src.config import MAX_TASKS_PER_DOCUMENT
from src.tasks.models import CONFIRMED, PROPOSED, TASK_STATUSES, Task

MONTHS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")

# Todos os padrões rodam sobre o texto sem acento e em minúsculas (ver _fold).
DAY_MONTH_YEAR = re.compile(
    r"(?<!\d)(?<!\d[/.-])(\d{1,2})(?:/(\d{1,2})/(\d{4}|\d{2})|([.-])(\d{1,2})\4(\d{4}))(?![\d/]|-\d)"
)
YEAR_MONTH_DAY = re.compile(r"(?<!\d)(?<!\d[/.-])(\d{4})-(\d{2})-(\d{2})(?![\d/]|-\d)")
DAY_MONTH_NAME_YEAR = re.compile(
    r"(?<!\d)(\d{1,2})o?(?:\s+de\s+|\s*[/-]\s*|\s+)"
    r"(janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"
    r"|jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)\.?"
    r"(?:(?:\s+de\s+|\s*[/-]\s*|\s+)(\d{4})|[/-](\d{2}))(?!\d)"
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
    "termino",
)
# Datas que aparecem perto de um prazo, mas são outra coisa.
OTHER_DATE_HINTS = (
    "emissao",
    "emitid",
    "leitura",
    "assinatura",
    "assinad",
    "nascimento",
    "inicio",
    "competencia",
    "referencia",
    "processamento",
)
# Palavras que só ligam uma data à anterior: "25/10, 25/11 e 25/12".
CONNECTORS = frozenset({"e", "ou", "a", "ate", "de", "em"})

def propose_tasks(documents: list[dict]) -> list[dict[str, str]]:
    # A data só conta se o texto perto dela falar de prazo.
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
    # Se a pessoa já dispensou a sugestão, ela não volta.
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
    lines = [line.strip() for line in text.splitlines()]
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    for index, line in enumerate(lines):
        previous = lines[index - 1] if index else ""
        following = lines[index + 1] if index + 1 < len(lines) else ""

        for due_date in _deadlines_in(line, previous, following):
            if due_date in seen:
                continue

            seen.add(due_date)
            # Sem rótulo na própria linha, as vizinhas explicam a data.
            parts = [line] if _labels_in(_fold(line)) else [previous, line, following]
            found.append(
                _task(
                    source_name=source_name,
                    title=f"Prazo em {due_date}",
                    due_date=due_date,
                    evidence=_shorten(" ".join(part for part in parts if part)),
                )
            )

    return found

def _deadlines_in(line: str, previous: str, following: str) -> list[str]:
    # Cada data pertence ao rótulo mais próximo. "Emissão" não é prazo, mesmo
    # quando a linha de baixo fala de vencimento.
    folded = _fold(line)
    dates = _find_dates(folded)

    if not dates:
        return []

    before = _neighbor_labels(previous)
    gaps = _text_before_each_date(folded, dates)

    if not any(_has_words(gap) for gap in gaps) and not _has_words(folded[dates[-1][1]:]):
        return _deadlines_in_bare_line(dates, before, _neighbor_labels(following))

    found = []
    is_deadline: bool | None = None

    for position, (_start, end, due_date) in enumerate(dates):
        gap = gaps[position]
        labels = _labels_in(gap)

        if labels:
            is_deadline = labels[-1]
        elif ":" in gap:
            # Começou outro campo, como "Data: 02/10/2026".
            is_deadline = None
        elif position == 0:
            is_deadline = before[-1] if before else None

            if is_deadline is None and len(dates) == 1:
                # "25/10/2026 é o prazo final"
                is_deadline = next(iter(_labels_in(folded[end:])), None)

        if is_deadline:
            found.append(due_date)

    return found

def _deadlines_in_bare_line(
    dates: list[tuple[int, int, str]],
    before: list[bool],
    after: list[bool],
) -> list[str]:
    # Linha só com datas. O rótulo está na linha de cima ou, em alguns PDFs, na de baixo.
    labels = before or after

    if not labels:
        return []

    # "Emissão   Vencimento" em cima de duas datas: uma para cada, na ordem.
    if len(labels) == len(dates):
        return [date[2] for date, is_deadline in zip(dates, labels) if is_deadline]

    return [date[2] for date in dates] if labels[-1] else []

def _neighbor_labels(line: str) -> list[bool]:
    # Se a linha vizinha já tem data, o rótulo é dela.
    folded = _fold(line)
    return [] if _find_dates(folded) else _labels_in(folded)

def _labels_in(folded: str) -> list[bool]:
    # True para rótulo de prazo, False para rótulo de outra data, na ordem do texto.
    labels = []

    for token in TOKEN_PATTERN.findall(folded):
        if token.startswith(DEADLINE_HINTS):
            labels.append(True)
        elif token.startswith(OTHER_DATE_HINTS):
            labels.append(False)

    return labels

def _text_before_each_date(folded: str, dates: list[tuple[int, int, str]]) -> list[str]:
    starts = [0, *(end for _start, end, _date in dates)]
    return [folded[begin:date[0]] for begin, date in zip(starts, dates)]

def _has_words(folded: str) -> bool:
    return any(token not in CONNECTORS for token in re.findall(r"[a-z]+", folded))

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

def _find_dates(folded: str) -> list[tuple[int, int, str]]:
    # (começo, fim, "dd/mm/aaaa"), na ordem do texto. 25/10/2026 é 25 de outubro.
    found = []

    for match in DAY_MONTH_YEAR.finditer(folded):
        day, month, year, _separator, other_month, other_year = match.groups()
        found.append((match, day, month or other_month, year or other_year))

    for match in YEAR_MONTH_DAY.finditer(folded):
        year, month, day = match.groups()
        found.append((match, day, month, year))

    for match in DAY_MONTH_NAME_YEAR.finditer(folded):
        day, name, year, short_year = match.groups()
        found.append((match, day, MONTHS.index(name[:3]) + 1, year or short_year))

    dates = []

    for match, day, month, year in found:
        full_year = int(year) + 2000 if len(year) == 2 else int(year)

        try:
            due_date = date(full_year, int(month), int(day))
        except ValueError:
            continue

        dates.append((match.start(), match.end(), due_date.strftime("%d/%m/%Y")))

    return sorted(dates)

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

    dates = _find_dates(_fold(text))
    return dates[0][2] if dates else None

def _has_deadline_signal(text: str) -> bool:
    return True in _labels_in(_fold(text))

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
