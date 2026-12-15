from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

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
    "Ainda não tenho fontes. "
    "Envie um documento ou uma planilha para eu investigar."
)

NO_EXTRACTABLE_TEXT_MESSAGE = (
    "Essas fontes não têm texto legível. "
    "Um PDF escaneado pode precisar de OCR antes da investigação."
)

def answer_without_model(documents: list[dict]) -> str | None:
    # Sem texto para ler, não chama o modelo.
    if not documents:
        return NO_SOURCES_MESSAGE

    if not any(has_usable_content(document) for document in documents):
        return NO_EXTRACTABLE_TEXT_MESSAGE

    return None

@dataclass(frozen=True)
class Investigation:
    answer: str
    evidence: tuple[Evidence, ...] = ()


def investigate(
    question: str,
    documents: list[dict],
    generate: Callable[[str], str],
) -> str:
    return investigate_with_sources(question, documents, generate).answer


def investigate_with_sources(
    question: str,
    documents: list[dict],
    generate: Callable[[str], str],
) -> Investigation:
    # Devolve a resposta e os trechos que foram para o modelo, para a tela mostrar.
    direct_answer = answer_without_model(documents)

    if direct_answer is not None:
        return Investigation(direct_answer)

    evidence = collect_evidence(question, documents)
    prompt = build_investigation_prompt(question, evidence)
    return Investigation(generate(prompt), tuple(evidence))

def collect_evidence(question: str, documents: list[dict]) -> list[Evidence]:
    # O resumo da tabela sempre entra. O texto vai só nos trechos ligados à pergunta.
    notes: list[Evidence] = []
    profiles: list[Evidence] = []
    chunks: list[TextChunk] = []
    position = 0

    for document in documents:
        source_name = str(document.get("name", "source"))
        warning = document.get("warning")

        if warning:
            notes.append(Evidence(source_name, str(warning), f"{source_name} · aviso"))

        content = document.get("content")

        if isinstance(content, pd.DataFrame):
            profiles.append(
                Evidence(
                    source_name,
                    render_profile(
                        summarize_dataframe(content),
                        excerpt_row_limit=MAX_SPREADSHEET_ROWS_IN_PROMPT,
                    ),
                    f"{source_name} · perfil calculado",
                )
            )
            text = _dataframe_excerpt(content)
        else:
            text = str(content or "")

        for piece in chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP):
            chunks.append(TextChunk(source_name, piece, position))
            position += 1

    # Número do trecho dentro do próprio arquivo, contando a partir de 1.
    number_in_source: dict[int, int] = {}
    seen: Counter = Counter()
    for chunk in chunks:
        seen[chunk.source_name] += 1
        number_in_source[chunk.position] = seen[chunk.source_name]

    excerpts = [
        Evidence(
            chunk.source_name,
            chunk.text,
            f"{chunk.source_name} · trecho {number_in_source[chunk.position]}",
        )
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
