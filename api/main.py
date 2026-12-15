"""API do LifeAdmin AI.

A lógica continua em src/ (leitura, busca, prompt, planilhas e prazos).
Esta camada só recebe arquivos e perguntas pela web e devolve JSON.
Quando a pasta web/dist existe, a API também serve a interface React.

    uvicorn api.main:app --reload
"""

from __future__ import annotations

import math
import os
from collections.abc import Callable
from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import (
    Answer,
    DatasetOut,
    DocumentOut,
    Health,
    Question,
    SourceOut,
    TaskOut,
    TaskUpdate,
    UploadError,
    UploadResult,
)
from api.store import MAX_DOCUMENTS_PER_SESSION, Session, SessionStore
from src.ai.ai_service import investigate_with_sources
from src.config import MAX_UPLOAD_BYTES, MODEL_NAME, PREVIEW_CHARACTER_LIMIT
from src.data.service import summarize_dataframe
from src.documents.router import SUPPORTED_EXTENSIONS
from src.documents.service import DocumentIngestionError, content_to_text, ingest_file, is_dataset
from src.tasks.service import set_task_status

WEB_DIST = Path(__file__).resolve().parents[1] / "web" / "dist"
SAMPLE_ROWS = 50


class _NamedUpload(BytesIO):
    # Os leitores de src/ esperam um arquivo com .name, como o do Streamlit.
    def __init__(self, content: bytes, name: str):
        super().__init__(content)
        self.name = name
        self.size = len(content)


def _default_generate(prompt: str) -> str:
    from src.ai.gemini_client import generate_response

    return generate_response(prompt)


def create_app(
    generate: Callable[[str], str] = _default_generate,
    store: SessionStore | None = None,
    serve_web: bool = True,
) -> FastAPI:
    app = FastAPI(title="LifeAdmin AI", version="2.0.0")
    sessions = store or SessionStore()

    def current_session(x_session_id: str = Header(...)) -> Session:
        try:
            return sessions.get(x_session_id)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @app.get("/api/health", response_model=Health)
    def health() -> Health:
        return Health(
            status="ok",
            model=MODEL_NAME,
            model_configured=bool(os.getenv("GEMINI_API_KEY")),
        )

    @app.get("/api/documents", response_model=list[DocumentOut])
    def list_documents(session: Session = Depends(current_session)) -> list[DocumentOut]:
        return [_document_out(d) for d in session.documents]

    @app.post("/api/documents", response_model=UploadResult)
    async def upload_documents(
        files: list[UploadFile] = File(...),
        session: Session = Depends(current_session),
    ) -> UploadResult:
        added: list[DocumentOut] = []
        errors: list[UploadError] = []

        for upload in files:
            name = Path(upload.filename or "arquivo").name
            extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""

            if extension not in SUPPORTED_EXTENSIONS:
                errors.append(UploadError(name=name, message="Tipo de arquivo não suportado."))
                continue

            content = await upload.read(MAX_UPLOAD_BYTES + 1)
            known = {d["name"] for d in session.documents}
            if name not in known and len(session.documents) >= MAX_DOCUMENTS_PER_SESSION:
                errors.append(
                    UploadError(name=name, message=f"Limite de {MAX_DOCUMENTS_PER_SESSION} arquivos por sessão.")
                )
                continue

            try:
                document = ingest_file(_NamedUpload(content, name))
            except DocumentIngestionError as error:
                errors.append(UploadError(name=name, message=str(error)))
                continue

            session.add_document(document)
            added.append(_document_out(document))

        return UploadResult(added=added, errors=errors)

    @app.delete("/api/documents/{name}", status_code=204)
    def delete_document(name: str, session: Session = Depends(current_session)) -> None:
        if not session.remove_document(name):
            raise HTTPException(status_code=404, detail="Arquivo não encontrado.")

    @app.get("/api/datasets", response_model=list[DatasetOut])
    def list_datasets(session: Session = Depends(current_session)) -> list[DatasetOut]:
        return [_dataset_out(d) for d in session.documents if is_dataset(d)]

    @app.get("/api/tasks", response_model=list[TaskOut])
    def list_tasks(session: Session = Depends(current_session)) -> list[TaskOut]:
        session.sync()
        return [TaskOut(**_task_fields(t)) for t in session.tasks]

    @app.patch("/api/tasks/{task_id}", response_model=TaskOut)
    def update_task(task_id: str, update: TaskUpdate, session: Session = Depends(current_session)) -> TaskOut:
        if not any(t["id"] == task_id for t in session.tasks):
            raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
        session.tasks = set_task_status(session.tasks, task_id, update.status)
        task = next(t for t in session.tasks if t["id"] == task_id)
        return TaskOut(**_task_fields(task))

    @app.post("/api/ask", response_model=Answer)
    def ask(body: Question, session: Session = Depends(current_session)) -> Answer:
        called = {"value": False}

        def tracked_generate(prompt: str) -> str:
            called["value"] = True
            return generate(prompt)

        try:
            result = investigate_with_sources(body.question.strip(), list(session.documents), tracked_generate)
        except Exception as error:  # erro do modelo vira mensagem, não tela quebrada
            raise HTTPException(status_code=502, detail=_model_error_message(error)) from error

        return Answer(
            answer=result.answer,
            sources=[SourceOut(label=e.reference, content=e.content) for e in result.evidence],
            model_called=called["value"],
        )

    if serve_web and WEB_DIST.is_dir():
        app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

        @app.get("/{path:path}", include_in_schema=False)
        def spa(path: str) -> FileResponse:
            candidate = (WEB_DIST / path).resolve()
            if path and candidate.is_file() and WEB_DIST in candidate.parents:
                return FileResponse(candidate)
            return FileResponse(WEB_DIST / "index.html")

    return app


def _model_error_message(error: Exception) -> str:
    # A mensagem vai para a tela: diz o que fazer, sem expor caminhos do servidor.
    text = str(error)
    if "GEMINI_API_KEY" in text:
        return "A chave do Gemini não está configurada no servidor. Coloque GEMINI_API_KEY no .env e reinicie a API."
    if "indisponível" in text:
        return "O Gemini está ocupado agora. Tente de novo em alguns segundos."
    return "Não consegui falar com o modelo. Tente de novo; se continuar, confira a chave e o nome do modelo no .env."


def _document_out(document: dict) -> DocumentOut:
    text = content_to_text(document["content"])
    return DocumentOut(
        name=document["name"],
        type=document["type"],
        warning=document.get("warning"),
        is_dataset=is_dataset(document),
        characters=len(text),
        preview=text[:PREVIEW_CHARACTER_LIMIT],
        preview_truncated=len(text) > PREVIEW_CHARACTER_LIMIT,
    )


def _dataset_out(document: dict) -> DatasetOut:
    frame: pd.DataFrame = document["content"]
    summary = summarize_dataframe(frame)
    sample = frame.head(SAMPLE_ROWS).astype(object).where(frame.head(SAMPLE_ROWS).notna(), None)
    records = [
        {str(k): _json_value(v) for k, v in row.items()}
        for row in sample.to_dict(orient="records")
    ]
    return DatasetOut(
        name=document["name"],
        rows=summary.row_count,
        columns=list(summary.column_names),
        numeric=[vars(n) for n in summary.numeric],
        breakdown=[vars(c) for c in summary.breakdown],
        breakdown_value_column=summary.breakdown_value_column,
        breakdown_category_column=summary.breakdown_category_column,
        sample=records,
        sample_truncated=summary.row_count > SAMPLE_ROWS,
        warning=document.get("warning"),
        total_rows_ignored=summary.total_rows_ignored,
    )


def _json_value(value: object) -> object:
    if value is None:
        return None
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)


def _task_fields(task: dict) -> dict:
    return {k: task[k] for k in ("id", "title", "due_date", "source_name", "evidence", "status")}


app = create_app()
