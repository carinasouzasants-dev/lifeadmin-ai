import re
from html import escape

BOLD_PATTERN = re.compile(r"\*\*(.+?)\*\*")
CODE_PATTERN = re.compile(r"`([^`]+)`")
LIST_PATTERN = re.compile(r"^(?:[-•]|\d+[.)])\s+(.*)$")
BOLD_LABEL_PATTERN = re.compile(r"^\*\*.+?\*\*")


def render_markdown(text: str) -> str:
    """Turn a small, safe slice of Markdown into HTML.

    Supports bold, inline code, paragraphs and lists. The text is escaped
    before any tag is added, so a source cannot inject HTML.
    """

    normalized = text.replace("\r\n", "\n")
    normalized = re.sub(r"\*\*\s+\*\*", "**", normalized)
    lines = normalized.split("\n")
    blocks: list[str] = []
    paragraph: list[str] = []
    bold_labels: list[str] = []
    list_items: list[str] = []

    def flush_paragraph() -> None:
        if not paragraph:
            return

        body = "<br>".join(_inline(line) for line in paragraph)
        blocks.append(f"<p>{body}</p>")
        paragraph.clear()

    def flush_bold_labels() -> None:
        if not bold_labels:
            return

        if len(bold_labels) == 1:
            paragraph.append(bold_labels[0])
            flush_paragraph()
        else:
            items = "".join(f"<li>{_inline(line)}</li>" for line in bold_labels)
            blocks.append(f"<ul>{items}</ul>")

        bold_labels.clear()

    def flush_list() -> None:
        if not list_items:
            return

        items = "".join(f"<li>{_inline(item)}</li>" for item in list_items)
        blocks.append(f"<ul>{items}</ul>")
        list_items.clear()

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            flush_bold_labels()
            flush_list()
            flush_paragraph()
            continue

        list_item = _list_item(line)

        if list_item is not None:
            flush_bold_labels()
            flush_paragraph()
            list_items.append(list_item)
            continue

        if BOLD_LABEL_PATTERN.match(line):
            flush_list()
            flush_paragraph()
            bold_labels.append(line)
            continue

        flush_bold_labels()
        flush_list()
        paragraph.append(line)

    flush_bold_labels()
    flush_list()
    flush_paragraph()
    return "".join(blocks)


def _list_item(line: str) -> str | None:
    if line.startswith("**"):
        return None

    match = LIST_PATTERN.match(line)

    if match is None:
        return None

    return match.group(1).strip()


def _inline(text: str) -> str:
    pieces: list[str] = []
    cursor = 0

    for match in CODE_PATTERN.finditer(text):
        pieces.append(_bold(text[cursor:match.start()]))
        pieces.append(f"<code>{escape(match.group(1))}</code>")
        cursor = match.end()

    pieces.append(_bold(text[cursor:]))
    return "".join(pieces)


def _bold(text: str) -> str:
    pieces: list[str] = []
    cursor = 0

    for match in BOLD_PATTERN.finditer(text):
        pieces.append(escape(text[cursor:match.start()]))
        pieces.append(f"<strong>{escape(match.group(1))}</strong>")
        cursor = match.end()

    pieces.append(escape(text[cursor:]))
    return "".join(pieces)
