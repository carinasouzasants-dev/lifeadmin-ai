import pandas as pd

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
