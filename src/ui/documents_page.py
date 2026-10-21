from html import escape

import streamlit as st

from src.config import PREVIEW_CHARACTER_LIMIT
from src.documents.service import content_to_text
from src.ui.chrome import render_empty_state, render_workspace_header


def render_documents() -> None:
    """Render the document workspace."""

    render_workspace_header(
        title="Documents",
        subtitle=(
            "Manage the documents available to LifeAdmin AI. "
            "These sources can be used when investigating "
            "your questions."
        ),
    )

    documents = st.session_state.processed_documents

    if not documents:
        render_empty_state("No documents have been uploaded yet.")
        return

    for document in documents:
        render_document(document)


def render_document(document: dict) -> None:
    """Render one stored source."""

    name = escape(document["name"])
    file_type = escape(document["type"])
    warning = document.get("warning")
    availability = warning or "Available to AI"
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
        f"View content · {document['name']}",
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

    return text[:PREVIEW_CHARACTER_LIMIT] + "\n\n[Preview truncated]"
