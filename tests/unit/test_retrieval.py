from src.ai.retrieval import TextChunk, retrieve_chunks


def test_question_about_a_due_date_skips_unrelated_text():
    chunks = [
        TextChunk("bolo.txt", "Receita de bolo de cenoura com farinha e acucar", 0),
        TextChunk("conta.txt", "Conta de energia. Vencimento: 25/10/2026. Valor 342,80", 1),
    ]

    selected = retrieve_chunks("Quando vence a conta de energia?", chunks, top_k=1)

    assert [chunk.source_name for chunk in selected] == ["conta.txt"]


def test_prefix_match_connects_vence_and_vencimento():
    chunks = [
        TextChunk("outro.txt", "Nada relevante neste arquivo", 0),
        TextChunk("conta.txt", "Vencimento em 25/10/2026", 1),
    ]

    selected = retrieve_chunks("quando vence?", chunks, top_k=1)

    assert selected[0].source_name == "conta.txt"
