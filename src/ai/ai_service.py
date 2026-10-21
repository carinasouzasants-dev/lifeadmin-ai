from collections.abc import Callable

import pandas as pd

from src.ai.chunking import chunk_text
from src.ai.prompt_builder import Evidence, build_investigation_prompt
from src.ai.retrieval import TextChunk, retrieve_chunks
from src.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    MAX_SPREADSHEET_ROWS_IN_PROMPT,
    RETRIEVAL_TOP_K,
)
from src.data.service import render_profile, summarize_dataframe

NO_SOURCES_MESSAGE = (
    "I don't have any sources yet. "
    "Upload a document or dataset so I can "
    "investigate your information."
)

NO_EXTRACTABLE_TEXT_MESSAGE = (
    "These sources do not contain extractable text. "
    "A scanned PDF may need OCR before it can be investigated."
)


def answer_without_model(documents: list[dict]) -> str | None:
    """Return a direct answer when calling the model would not help."""

    if not documents:
        return NO_SOURCES_MESSAGE

    if not any(has_usable_content(document) for document in documents):
        return NO_EXTRACTABLE_TEXT_MESSAGE

    return None


def investigate(
    question: str,
    documents: list[dict],
    generate: Callable[[str], str],
) -> str:
    """Answer from retrieved evidence. `generate` performs the model call."""

    direct_answer = answer_without_model(documents)

    if direct_answer is not None:
        return direct_answer

    prompt = build_investigation_prompt(
        question,
        collect_evidence(question, documents),
    )
    return generate(prompt)


def collect_evidence(question: str, documents: list[dict]) -> list[Evidence]:
    """Keep dataset profiles and only the text chunks related to the question."""

    notes: list[Evidence] = []
    profiles: list[Evidence] = []
    chunks: list[TextChunk] = []
    position = 0

    for document in documents:
        source_name = str(document.get("name", "source"))
        warning = document.get("warning")

        if warning:
            notes.append(Evidence(source_name, str(warning)))

        content = document.get("content")

        if isinstance(content, pd.DataFrame):
            profiles.append(
                Evidence(
                    source_name,
                    render_profile(
                        summarize_dataframe(content),
                        excerpt_row_limit=MAX_SPREADSHEET_ROWS_IN_PROMPT,
                    ),
                )
            )
            text = _dataframe_excerpt(content)
        else:
            text = str(content or "")

        for piece in chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP):
            chunks.append(TextChunk(source_name, piece, position))
            position += 1

    excerpts = [
        Evidence(chunk.source_name, chunk.text)
        for chunk in retrieve_chunks(question, chunks, RETRIEVAL_TOP_K)
    ]
    return notes + profiles + excerpts


def has_usable_content(document: dict) -> bool:
    content = document.get("content")

    if isinstance(content, pd.DataFrame):
        return not content.empty

    return bool(str(content or "").strip())


def _dataframe_excerpt(frame: pd.DataFrame) -> str:
    if frame.empty:
        return ""

    return frame.head(MAX_SPREADSHEET_ROWS_IN_PROMPT).to_string(index=False)
