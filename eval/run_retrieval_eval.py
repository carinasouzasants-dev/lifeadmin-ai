"""Avaliação da busca de trechos, sem chamar o Gemini.

Para cada pergunta de eval/perguntas.json, a busca recebe todos os trechos do
corpus fictício e devolve os 4 melhores. Uma pergunta conta como acerto quando
algum desses 4 trechos vem do arquivo certo e contém a evidência esperada.

Métricas:
- acerto@1: fração das perguntas em que o trecho certo vem em primeiro;
- acerto@4: fração das perguntas com o trecho certo entre os 4 primeiros;
- MRR: média de 1/posição do primeiro trecho certo (0 se não aparecer).

As perguntas estão divididas em "ajuste" (usadas para melhorar a busca) e
"teste" (só para medir). O número que vale é o do grupo teste.

    python -m eval.run_retrieval_eval
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from eval.baselines import retrieval_v1
from src.ai import retrieval
from src.ai.chunking import chunk_text
from src.config import CHUNK_OVERLAP, CHUNK_SIZE, RETRIEVAL_TOP_K

EVAL_DIR = Path(__file__).resolve().parent
CORPUS_DIR = EVAL_DIR / "corpus"
QUESTIONS_FILE = EVAL_DIR / "perguntas.json"
RESULTS_FILE = EVAL_DIR / "resultados.json"

RETRIEVERS = {
    "v1 (palavras + prefixo)": (retrieval_v1.TextChunk, retrieval_v1.retrieve_chunks),
    "v2 (BM25 + prefixo + sinônimos)": (retrieval.TextChunk, retrieval.retrieve_chunks),
}


def load_questions() -> list[dict]:
    return json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))


def build_chunks(chunk_cls) -> list:
    chunks = []
    position = 0
    for path in sorted(CORPUS_DIR.glob("*.txt")):
        for piece in chunk_text(path.read_text(encoding="utf-8"), CHUNK_SIZE, CHUNK_OVERLAP):
            chunks.append(chunk_cls(path.name, piece, position))
            position += 1
    return chunks


def first_hit_rank(question: dict, ranked: list) -> int | None:
    for rank, chunk in enumerate(ranked, start=1):
        if chunk.source_name == question["fonte"] and question["evidencia"] in chunk.text:
            return rank
    return None


def evaluate(retrieve, chunks: list, questions: list[dict], top_k: int = RETRIEVAL_TOP_K) -> dict:
    groups: dict[str, list[int | None]] = defaultdict(list)
    misses = []
    for question in questions:
        rank = first_hit_rank(question, retrieve(question["pergunta"], chunks, top_k))
        for key in (question["split"], f'{question["split"]}/{question["tipo"]}', "todas"):
            groups[key].append(rank)
        if rank is None:
            misses.append(question["id"])

    def summarize(ranks: list[int | None]) -> dict:
        n = len(ranks)
        return {
            "n": n,
            "acerto@1": sum(r == 1 for r in ranks) / n,
            "acerto@4": sum(r is not None for r in ranks) / n,
            "mrr": sum(1 / r for r in ranks if r) / n,
        }

    return {"grupos": {k: summarize(v) for k, v in sorted(groups.items())}, "erros": misses}


def main() -> None:
    questions = load_questions()
    report = {}
    for name, (chunk_cls, retrieve) in RETRIEVERS.items():
        chunks = build_chunks(chunk_cls)
        report[name] = evaluate(retrieve, chunks, questions)

    order = ["teste", "teste/literal", "teste/parafrase", "ajuste", "todas"]
    for name, result in report.items():
        print(f"\n{name}")
        print(f"  {'grupo':16s} {'n':>3s} {'acerto@1':>9s} {'acerto@4':>9s} {'MRR':>6s}")
        for group in order:
            g = result["grupos"][group]
            print(f"  {group:16s} {g['n']:>3d} {g['acerto@1']:>9.0%} {g['acerto@4']:>9.0%} {g['mrr']:>6.2f}")
    for name, result in report.items():
        print(f"\nerros {name}: {', '.join(result['erros']) or 'nenhum'}")

    RESULTS_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
