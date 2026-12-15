import pandas as pd
import pytest

from src.tasks.models import CONFIRMED, DISMISSED, PROPOSED
from src.tasks.service import propose_tasks, set_task_status, sync_tasks


def test_text_deadline_becomes_one_suggestion():
    documents = [
        {
            "name": "conta.txt",
            "type": "TXT",
            "content": (
                "Conta de energia\n"
                "Valor: R$ 342,80\n"
                "Vencimento: 25/10/2026\n"
            ),
        }
    ]

    tasks = propose_tasks(documents)

    assert len(tasks) == 1
    assert tasks[0]["due_date"] == "25/10/2026"
    assert tasks[0]["status"] == PROPOSED
    assert tasks[0]["origin"] == "inferred"
    assert "conta.txt" == tasks[0]["source_name"]


def test_spreadsheet_deadline_column_creates_one_task_per_row():
    documents = [
        {
            "name": "gastos.csv",
            "type": "CSV",
            "content": pd.DataFrame(
                {
                    "categoria": ["energia", "internet"],
                    "valor": [342.80, 99.90],
                    "vencimento": ["25/10/2026", "10/11/2026"],
                }
            ),
        }
    ]

    titles = {task["title"] for task in propose_tasks(documents)}

    assert titles == {
        "energia · 25/10/2026",
        "internet · 10/11/2026",
    }


def test_dismissed_suggestion_is_not_created_again():
    documents = [
        {
            "name": "conta.txt",
            "content": "Vencimento: 25/10/2026",
        }
    ]
    first = propose_tasks(documents)
    dismissed = set_task_status(first, first[0]["id"], DISMISSED)

    synced = sync_tasks(documents, dismissed)

    assert len(synced) == 1
    assert synced[0]["status"] == DISMISSED


def test_confirming_changes_only_the_selected_task():
    tasks = [
        {"id": "a", "status": PROPOSED},
        {"id": "b", "status": PROPOSED},
    ]

    updated = set_task_status(tasks, "a", CONFIRMED)

    assert updated[0]["status"] == CONFIRMED
    assert updated[1]["status"] == PROPOSED


def _due_dates(text: str) -> list[str]:
    return [task["due_date"] for task in propose_tasks([{"name": "conta.txt", "content": text}])]


@pytest.mark.parametrize(
    "text",
    [
        "Emissão: 01/10/2026\nVencimento: 25/10/2026",
        "Vencimento: 25/10/2026\nEmissão: 01/10/2026",
        "Emissão: 01/10/2026 Vencimento: 25/10/2026",
        "Data: 01/10/2026. Reunião.\nPrazo para entregar: 25/10/2026.",
        "Vencimento\n25/10/2026",
        "Emissão    Vencimento\n01/10/2026    25/10/2026",
        "25/10/2026 é o prazo final",
        "O pagamento deve ser feito\npelo locatário até 25/10/2026",
        "Vigência com início em 01/10/2026 e prazo final em 25/10/2026",
    ],
)
def test_only_the_deadline_date_becomes_a_suggestion(text):
    assert _due_dates(text) == ["25/10/2026"]


@pytest.mark.parametrize(
    "written",
    ["25 de outubro de 2026", "25 DE OUTUBRO DE 2026", "25/out/2026", "25 out 2026", "25/10/26", "25.10.2026"],
)
def test_other_ways_to_write_the_date(written):
    assert _due_dates(f"Vencimento: {written}") == ["25/10/2026"]


def test_first_day_of_month_written_with_ordinal():
    assert _due_dates("Vencimento: 1º de março de 2027") == ["01/03/2027"]


def test_several_installments_after_one_label():
    assert _due_dates("Vencimentos: 25/10/2026, 25/11/2026 e 25/12/2026") == [
        "25/10/2026",
        "25/11/2026",
        "25/12/2026",
    ]


def test_invalid_date_is_ignored():
    assert _due_dates("Vencimento: 31/02/2026") == []


@pytest.mark.parametrize(
    "text",
    [
        "Vencimento.....25/10/2026",
        "Vencimento-25/10/2026",
        "Vencimento 25/10/2026-Valor R$ 10,00",
    ],
)
def test_date_glued_to_punctuation(text):
    assert _due_dates(text) == ["25/10/2026"]


def test_number_after_a_month_abbreviation_is_not_a_year():
    assert _due_dates("Vencimento do pedido: 2 set 10 peças") == []
