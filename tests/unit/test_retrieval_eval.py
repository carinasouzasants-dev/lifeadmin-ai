# A avaliação roda junto com os testes: se uma mudança na busca derrubar o
# acerto@4, o teste falha antes de chegar ao main.
from eval.run_retrieval_eval import build_chunks, evaluate, load_questions
from src.ai import retrieval


def test_every_question_has_its_evidence_in_the_corpus():
    from eval.run_retrieval_eval import CORPUS_DIR

    for question in load_questions():
        text = (CORPUS_DIR / question["fonte"]).read_text(encoding="utf-8")
        assert question["evidencia"] in text, question["id"]


def test_retrieval_keeps_the_right_chunk_in_the_top_4():
    result = evaluate(
        retrieval.retrieve_chunks,
        build_chunks(retrieval.TextChunk),
        load_questions(),
    )

    assert result["grupos"]["todas"]["acerto@4"] >= 0.98
