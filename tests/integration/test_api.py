import pytest
from fastapi.testclient import TestClient

from api.main import create_app
from api.store import SessionStore

SESSION = {"X-Session-Id": "sessao-teste-0001"}
BILL = ("conta.txt", "Conta de energia\nVencimento: 25/10/2026\nValor: R$ 342,80\n".encode(), "text/plain")
CSV = ("gastos.csv", "categoria,valor,vencimento\nenergia,\"342,80\",25/10/2026\ninternet,\"99,90\",10/11/2026\nagua,\"87,40\",05/11/2026\n".encode(), "text/csv")


@pytest.fixture
def prompts():
    return []


@pytest.fixture
def client(prompts):
    def fake_generate(prompt: str) -> str:
        prompts.append(prompt)
        return "A conta vence em 25/10/2026 [conta.txt · trecho 1]."

    return TestClient(create_app(generate=fake_generate, store=SessionStore(), serve_web=False))


def upload(client, *files, headers=SESSION):
    return client.post("/api/documents", files=[("files", f) for f in files], headers=headers)


def test_health_reports_model(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok" and body["model"]


def test_session_header_is_required_and_validated(client):
    assert client.get("/api/documents").status_code == 422
    assert client.get("/api/documents", headers={"X-Session-Id": "x"}).status_code == 400


def test_upload_lists_document_with_preview(client):
    result = upload(client, BILL).json()
    assert [d["name"] for d in result["added"]] == ["conta.txt"]
    docs = client.get("/api/documents", headers=SESSION).json()
    assert docs[0]["type"] == "TXT" and "25/10/2026" in docs[0]["preview"]


def test_sessions_are_isolated(client):
    upload(client, BILL)
    other = {"X-Session-Id": "outra-sessao-0002"}
    assert client.get("/api/documents", headers=other).json() == []


def test_unsupported_file_is_reported_not_stored(client):
    result = upload(client, ("foto.png", b"\x89PNG", "image/png")).json()
    assert result["added"] == [] and result["errors"][0]["name"] == "foto.png"
    assert client.get("/api/documents", headers=SESSION).json() == []


def test_same_name_replaces_document(client):
    upload(client, BILL)
    upload(client, ("conta.txt", b"Conta nova. Vencimento: 01/12/2026", "text/plain"))
    docs = client.get("/api/documents", headers=SESSION).json()
    assert len(docs) == 1 and "01/12/2026" in docs[0]["preview"]


def test_delete_document_and_its_tasks(client):
    upload(client, BILL)
    assert client.get("/api/tasks", headers=SESSION).json()
    assert client.delete("/api/documents/conta.txt", headers=SESSION).status_code == 204
    assert client.get("/api/tasks", headers=SESSION).json() == []
    assert client.delete("/api/documents/conta.txt", headers=SESSION).status_code == 404


def test_dataset_totals_are_calculated_in_python(client):
    upload(client, CSV)
    datasets = client.get("/api/datasets", headers=SESSION).json()
    valor = next(n for n in datasets[0]["numeric"] if n["column"] == "valor")
    assert round(valor["total"], 2) == 530.10
    assert datasets[0]["breakdown"][0] == {"category": "energia", "total": 342.8}
    assert len(datasets[0]["sample"]) == 3


def test_task_confirm_and_dismiss(client):
    upload(client, BILL)
    task = client.get("/api/tasks", headers=SESSION).json()[0]
    assert task["status"] == "proposed" and task["due_date"] == "25/10/2026"
    updated = client.patch(f"/api/tasks/{task['id']}", json={"status": "confirmed"}, headers=SESSION).json()
    assert updated["status"] == "confirmed"
    assert client.patch("/api/tasks/nao-existe", json={"status": "confirmed"}, headers=SESSION).status_code == 404
    assert client.patch(f"/api/tasks/{task['id']}", json={"status": "feito"}, headers=SESSION).status_code == 422


def test_dismissed_task_does_not_come_back(client):
    upload(client, BILL)
    task = client.get("/api/tasks", headers=SESSION).json()[0]
    client.patch(f"/api/tasks/{task['id']}", json={"status": "dismissed"}, headers=SESSION)
    upload(client, CSV)
    statuses = {t["id"]: t["status"] for t in client.get("/api/tasks", headers=SESSION).json()}
    assert statuses[task["id"]] == "dismissed"


def test_ask_without_sources_does_not_call_model(client, prompts):
    body = client.post("/api/ask", json={"question": "Quando vence?"}, headers=SESSION).json()
    assert body["model_called"] is False and body["sources"] == []
    assert prompts == []


def test_ask_returns_answer_and_sources(client, prompts):
    upload(client, BILL)
    body = client.post("/api/ask", json={"question": "Quando vence a conta de energia?"}, headers=SESSION).json()
    assert body["model_called"] is True
    assert body["answer"].startswith("A conta vence")
    assert body["sources"][0]["label"] == "conta.txt · trecho 1"
    assert '<fonte id="conta.txt · trecho 1">' in prompts[0]


def test_model_error_becomes_502_with_message():
    def broken(_prompt: str) -> str:
        raise RuntimeError("GEMINI_API_KEY não foi encontrada")

    client = TestClient(create_app(generate=broken, store=SessionStore(), serve_web=False))
    upload(client, BILL)
    response = client.post("/api/ask", json={"question": "Quando vence?"}, headers=SESSION)
    detail = response.json()["detail"]
    assert response.status_code == 502 and "GEMINI_API_KEY" in detail
    assert "/" not in detail  # não expõe caminho de pasta do servidor


def test_empty_question_is_rejected(client):
    assert client.post("/api/ask", json={"question": ""}, headers=SESSION).status_code == 422


def test_session_store_evicts_oldest():
    store = SessionStore(max_sessions=2)
    for sid in ("sessao-aaaa-1", "sessao-bbbb-2", "sessao-cccc-3"):
        store.get(sid)
    assert len(store) == 2


def test_replacing_a_file_drops_deadlines_it_no_longer_has(client):
    upload(client, BILL)
    upload(client, ("conta.txt", b"Vencimento: 10/11/2026", "text/plain"))

    tasks = client.get("/api/tasks", headers=SESSION).json()

    assert [t["due_date"] for t in tasks] == ["10/11/2026"]


def test_replacing_a_file_keeps_the_decision_on_the_same_deadline(client):
    upload(client, BILL)
    task = client.get("/api/tasks", headers=SESSION).json()[0]
    client.patch(f"/api/tasks/{task['id']}", json={"status": "confirmed"}, headers=SESSION)

    upload(client, BILL)

    tasks = client.get("/api/tasks", headers=SESSION).json()
    assert [(t["id"], t["status"]) for t in tasks] == [(task["id"], "confirmed")]


def test_spreadsheet_warning_reaches_the_screen_and_the_prompt(client, prompts):
    sheet = "item;valor\na;100,00\nb;100,00\nc;100,00\nd;100,00\ne;a combinar\n".encode()
    added = upload(client, ("gastos.csv", sheet, "text/csv")).json()["added"]
    client.post("/api/ask", json={"question": "Quanto gastei?"}, headers=SESSION)
    dataset = client.get("/api/datasets", headers=SESSION).json()[0]

    assert "a combinar" in added[0]["warning"]
    assert "a combinar" in dataset["warning"]
    assert "a combinar" in prompts[0]


def test_dataset_tells_how_many_total_rows_were_ignored(client):
    sheet = "item;valor\na;100,00\nb;200,00\nTotal;300,00\n".encode()
    upload(client, ("gastos.csv", sheet, "text/csv"))

    dataset = client.get("/api/datasets", headers=SESSION).json()[0]

    assert dataset["numeric"][0]["total"] == 300
    assert dataset["total_rows_ignored"] == 1
