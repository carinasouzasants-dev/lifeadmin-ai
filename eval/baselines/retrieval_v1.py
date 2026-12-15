# Cópia congelada da busca original (v1), usada só como base de comparação na avaliação.
import re
import unicodedata
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(r"[a-z0-9]{2,}")
PREFIX_MATCH_LENGTH = 4

STOPWORDS = frozenset(
    {
        "a",
        "o",
        "os",
        "as",
        "um",
        "uma",
        "de",
        "da",
        "do",
        "das",
        "dos",
        "e",
        "em",
        "no",
        "na",
        "nos",
        "nas",
        "que",
        "para",
        "com",
        "por",
        "quando",
        "qual",
        "quais",
        "como",
        "sobre",
        "isso",
        "essa",
        "esse",
        "the",
        "and",
        "or",
        "to",
        "of",
        "in",
        "on",
        "for",
        "is",
        "what",
        "when",
        "where",
        "this",
        "that",
        "with",
        "about",
    }
)

@dataclass(frozen=True)
class TextChunk:
    source_name: str
    text: str
    position: int

def retrieve_chunks(
    question: str,
    chunks: list[TextChunk],
    top_k: int = 4,
) -> list[TextChunk]:
    # Compara as palavras e também o começo delas, para "vence" achar "vencimento".
    # Se nada combinar, os primeiros trechos ainda vão para o modelo.
    if top_k <= 0 or not chunks:
        return []

    query_tokens = _query_tokens(question)

    if not query_tokens:
        return _first_chunks(chunks, top_k)

    scored = [
        (_score(query_tokens, _tokens(chunk.text)), chunk)
        for chunk in chunks
    ]
    scored.sort(key=lambda item: (-item[0], item[1].position))
    selected = [chunk for score, chunk in scored if score > 0]

    if not selected:
        return _first_chunks(chunks, top_k)

    return selected[:top_k]

def _first_chunks(chunks: list[TextChunk], top_k: int) -> list[TextChunk]:
    ordered = sorted(chunks, key=lambda chunk: chunk.position)
    return ordered[:top_k]

def _score(query_tokens: list[str], document_tokens: list[str]) -> float:
    if not query_tokens:
        return 0.0

    hits = sum(
        1
        for query_token in query_tokens
        if any(_related(query_token, document_token) for document_token in document_tokens)
    )
    return hits / len(query_tokens)

def _related(left: str, right: str) -> bool:
    if left == right:
        return True

    # Quatro letras iguais bastam. "venc" liga "vence" e "vencimento".
    return _common_prefix_length(left, right) >= PREFIX_MATCH_LENGTH

def _common_prefix_length(left: str, right: str) -> int:
    size = min(len(left), len(right))
    index = 0

    while index < size and left[index] == right[index]:
        index += 1

    return index

def _query_tokens(text: str) -> list[str]:
    return [token for token in _tokens(text) if token not in STOPWORDS]

def _tokens(text: str) -> list[str]:
    folded = _fold(text)
    return TOKEN_PATTERN.findall(folded)

def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return "".join(
        character
        for character in normalized
        if not unicodedata.combining(character)
    )
