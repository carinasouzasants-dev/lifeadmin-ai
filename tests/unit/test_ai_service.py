from src.ai.ai_service import (
    NO_SOURCES_MESSAGE,
    collect_evidence,
    investigate,
)
from src.ai.prompt_builder import build_investigation_prompt
from src.documents.service import ingest_file
from tests.support import FakeUploadedFile


def test_prompt_keeps_the_evidence_rules():
    prompt = build_investigation_prompt(
        "Qual é o valor?",
        [],
    )

    assert "Qual é o valor?" in prompt
    assert "Do not invent facts" in prompt
    assert "calculated by the application" in prompt


def test_question_without_sources_does_not_call_the_model():
    def fail_if_called(_prompt: str) -> str:
        raise AssertionError("The model should not be called without sources.")

    answer = investigate("Quando vence?", [], fail_if_called)

    assert answer == NO_SOURCES_MESSAGE


def test_investigation_sends_the_bill_and_not_the_recipe():
    bill = ingest_file(
        FakeUploadedFile(
            "Conta de energia\nVencimento: 25/10/2026\nValor: R$ 342,80\n".encode(),
            "conta.txt",
        )
    )
    recipe = ingest_file(
        FakeUploadedFile(
            "Receita de bolo de cenoura com farinha e acucar.\n".encode(),
            "bolo.txt",
        )
    )
    captured: dict[str, str] = {}

    def fake_generate(prompt: str) -> str:
        captured["prompt"] = prompt
        return "A conta vence em 25/10/2026."

    answer = investigate(
        "Quando vence a conta de energia?",
        [bill, recipe],
        fake_generate,
    )

    assert "25/10/2026" in captured["prompt"]
    assert "cenoura" not in captured["prompt"].lower()
    assert answer == "A conta vence em 25/10/2026."


def test_dataset_profile_is_included_even_when_rows_are_long():
    dataset = ingest_file(
        FakeUploadedFile(
            (
                "categoria,valor,vencimento\n"
                "energia,342.80,25/10/2026\n"
                "internet,99.90,10/11/2026\n"
                "agua,87.40,05/11/2026\n"
            ).encode(),
            "gastos.csv",
        )
    )

    evidence = collect_evidence("Qual é a soma?", [dataset])
    combined = "\n".join(item.content for item in evidence)

    assert "sum=530.10" in combined
    assert "Calculated by the application" in combined
