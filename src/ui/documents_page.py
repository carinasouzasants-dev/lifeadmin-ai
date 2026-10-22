from html import escape

import streamlit as st

from src.config import PREVIEW_CHARACTER_LIMIT
from src.documents.service import content_to_text
from src.ui.chrome import render_empty_state, render_workspace_header

def render_documents() -> None:
    render_workspace_header(
        title="Documentos",
        subtitle=(
            "Documentos disponíveis para o LifeAdmin. "
            "Eles entram na investigação das suas perguntas."
        ),
    )

    documents = st.session_state.processed_documents

    if not documents:
        render_empty_state("Nenhum documento foi enviado ainda.")
        return

    for document in documents:
        render_document(document)

def render_document(document: dict) -> None:
    name = escape(document["name"])
    file_type = escape(document["type"])
    warning = document.get("warning")
    availability = warning or "Disponível para a IA"
    content = escape(_preview(content_to_text(document["content"])))

    st.html(
        f"""
        <div class="document-summary">
            <div class="document-name">
                {name}
            </div>

            <div class="document-type">
                {file_type} · {escape(availability)}
            </div>
        </div>
        """
    )

    with st.expander(
        f"Ver conteúdo · {document['name']}",
        expanded=False,
    ):
        st.html(
            f"""
            <div class="document-content">
                {content}
            </div>
            """
        )

def _preview(text: str) -> str:
    if len(text) <= PREVIEW_CHARACTER_LIMIT:
        return text

    return text[:PREVIEW_CHARACTER_LIMIT] + "\n\n[Prévia cortada]"
