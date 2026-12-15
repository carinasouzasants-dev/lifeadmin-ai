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


def test_synonym_connects_luz_and_energia():
    chunks = [
        TextChunk("agua.txt", "Conta de agua. Total 117,40. Vencimento 18/10.", 0),
        TextChunk("energia.txt", "Fatura de energia eletrica. Total a pagar 342,80.", 1),
    ]

    selected = retrieve_chunks("quanto pago de luz?", chunks, top_k=1)

    assert selected[0].source_name == "energia.txt"


def test_question_words_do_not_pull_unrelated_text():
    chunks = [
        TextChunk("internet.txt", "Visita tecnica custa R$ 60,00 quando o defeito e do cliente.", 0),
        TextChunk("aluguel.txt", "O condominio e de R$ 420,00 por mes.", 1),
    ]

    selected = retrieve_chunks("Quanto custa o condomínio?", chunks, top_k=1)

    assert selected[0].source_name == "aluguel.txt"


def test_rare_word_outweighs_common_word():
    chunks = [
        TextChunk("a.txt", "valor valor valor do pagamento mensal", 0),
        TextChunk("b.txt", "a caucao foi de tres alugueis, valor depositado em poupanca", 1),
    ]

    selected = retrieve_chunks("qual o valor da caução?", chunks, top_k=1)

    assert selected[0].source_name == "b.txt"
