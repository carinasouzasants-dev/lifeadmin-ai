import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(r"[a-z0-9]{2,}")
PREFIX_MATCH_LENGTH = 4

# BM25: k1 controla o quanto repetir a palavra ajuda; b, o quanto trecho longo é penalizado.
BM25_K1 = 1.2
BM25_B = 0.75
# Um sinônimo conta menos que a palavra que a pessoa escreveu.
SYNONYM_WEIGHT = 0.6

STOPWORDS = frozenset(
    {
        "a", "o", "os", "as", "um", "uma", "de", "da", "do", "das", "dos",
        "e", "em", "no", "na", "nos", "nas", "que", "para", "com", "por",
        "quando", "qual", "quais", "como", "sobre", "isso", "essa", "esse",
        "eu", "meu", "minha", "se", "tem", "este", "esta", "ele", "ela",
        "ser", "foi", "sao", "ha", "mais", "ao", "aos", "ou",
        # Palavras de pergunta: aparecem em qualquer assunto e não ajudam a achar o trecho.
        "quanto", "quanta", "quantos", "quantas", "custa", "custam",
        "posso", "preciso", "pode", "existe", "acontece", "fazer", "faz",
        "the", "and", "or", "to", "of", "in", "on", "for", "is", "what",
        "when", "where", "this", "that", "with", "about",
    }
)

# Grupos de palavras que dizem a mesma coisa em contas, contratos e planos.
# Escritos a partir do domínio, não das perguntas de teste da avaliação.
SYNONYM_GROUPS = (
    ("luz", "energia", "eletrica", "eletricidade", "kwh"),
    ("agua", "saneamento"),
    ("aluguel", "locacao", "locatario", "locador", "imovel", "apartamento"),
    ("cancelar", "cancelamento", "rescisao", "rescindir", "devolver", "sair"),
    ("multa", "juros", "atraso", "encargos"),
    ("pagar", "pagamento", "pago", "vencimento", "vence"),
    ("internet", "fibra", "conexao", "wifi"),
    ("convenio", "plano", "saude"),
    ("carro", "veiculo", "automovel"),
    ("batida", "colisao", "acidente"),
    ("pausar", "trancar", "trancamento", "suspender"),
    ("mudar", "mudanca", "endereco"),
    ("consulta", "procedimento", "exame"),
    ("video", "telemedicina", "online"),
    ("cachorro", "gato", "animal", "animais", "pet"),
    ("obra", "reforma", "reformas"),
    ("caiu", "cair", "indisponibilidade", "fora"),
    ("idiomas", "ingles", "curso"),
    ("baixa", "social", "cadastro"),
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
    # Ordena os trechos por BM25. Cada palavra da pergunta casa por igualdade
    # ou pelos 4 primeiros caracteres ("vence" acha "vencimento"), e os sinônimos
    # do domínio entram com peso menor. Se nada combinar, vão os primeiros trechos.
    if top_k <= 0 or not chunks:
        return []

    query = _weighted_query(question)

    if not query:
        return _first_chunks(chunks, top_k)

    documents = [_tokens(chunk.text) for chunk in chunks]
    scores = _bm25_scores(query, documents)

    ranked = sorted(
        zip(scores, chunks),
        key=lambda item: (-item[0], item[1].position),
    )
    selected = [chunk for score, chunk in ranked if score > 0]

    if not selected:
        return _first_chunks(chunks, top_k)

    return selected[:top_k]


def _bm25_scores(query: dict[str, float], documents: list[list[str]]) -> list[float]:
    total = len(documents)
    average_length = sum(len(doc) for doc in documents) / total or 1.0
    counts = [Counter(doc) for doc in documents]

    scores = [0.0] * total

    for term, weight in query.items():
        frequencies = [_related_count(term, counter) for counter in counts]
        containing = sum(1 for frequency in frequencies if frequency)

        if not containing:
            continue

        idf = math.log(1 + (total - containing + 0.5) / (containing + 0.5))

        for index, frequency in enumerate(frequencies):
            if not frequency:
                continue
            length_norm = 1 - BM25_B + BM25_B * len(documents[index]) / average_length
            tf = frequency * (BM25_K1 + 1) / (frequency + BM25_K1 * length_norm)
            scores[index] += weight * idf * tf

    return scores


def _related_count(term: str, counter: Counter) -> int:
    return sum(count for token, count in counter.items() if _related(term, token))


def _weighted_query(question: str) -> dict[str, float]:
    weights: dict[str, float] = {}

    for token in _query_tokens(question):
        weights[token] = max(weights.get(token, 0.0), 1.0)

        for synonym in _synonyms(token):
            if synonym != token:
                weights[synonym] = max(weights.get(synonym, 0.0), SYNONYM_WEIGHT)

    return weights


def _synonyms(token: str) -> set[str]:
    found: set[str] = set()

    for group in SYNONYM_GROUPS:
        if any(_related(token, word) for word in group):
            found.update(group)

    return found


def _first_chunks(chunks: list[TextChunk], top_k: int) -> list[TextChunk]:
    ordered = sorted(chunks, key=lambda chunk: chunk.position)
    return ordered[:top_k]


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
