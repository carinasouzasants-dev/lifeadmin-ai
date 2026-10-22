from html import escape

import streamlit as st

from src.documents.router import SUPPORTED_EXTENSIONS
from src.documents.service import DocumentIngestionError, ingest_file, is_dataset
from src.tasks.service import pending_tasks
from src.ui.state import ensure_tasks_synced

def render_sidebar() -> None:
    ensure_tasks_synced()

    with st.sidebar:
        render_brand()
        render_workspace_navigation()
        render_sources()
        render_status()

def render_brand() -> None:
    st.html(
        """
        <div>
            <div class="brand-title">✦ LifeAdmin</div>
            <div class="brand-subtitle">assistente com IA</div>
        </div>
        """
    )
    st.html('<div class="sidebar-divider"></div>')

def render_workspace_navigation() -> None:
    st.html('<div class="sidebar-section">Área</div>')

    navigation = [
        ("⌂  Visão geral", "Overview", "overview_button"),
        ("▣  Documentos", "Documents", "documents_button"),
        ("◫  Dados", "Data", "data_button"),
        ("✓  Tarefas", "Tasks", "tasks_button"),
    ]

    for label, workspace, key in navigation:
        if st.button(label, width="stretch", key=key):
            st.session_state.active_workspace = workspace
            st.rerun()

def render_sources() -> None:
    st.html('<div class="sidebar-divider"></div>')

    document_count = len(st.session_state.processed_documents)

    st.html(
        f"""
        <div class="sources-heading">
            <div class="sources-title">Fontes</div>
            <div class="sources-count">{document_count}</div>
        </div>

        <div class="sources-description">
            Envie documentos e planilhas para o LifeAdmin investigar.
        </div>
        """
    )

    uploaded_files = st.file_uploader(
        "Enviar fontes",
        type=list(SUPPORTED_EXTENSIONS),
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="source_uploader",
    )
    process_uploaded_files(uploaded_files)
    _render_source_list()

def render_status() -> None:
    document_count = len(st.session_state.processed_documents)
    dataset_count = sum(
        1
        for document in st.session_state.processed_documents
        if is_dataset(document)
    )
    pending_count = len(pending_tasks(st.session_state.tasks))
    document_label = "documento" if document_count == 1 else "documentos"
    data_label = _count_label(dataset_count, "planilha", "planilhas", "Nenhum dado")
    task_label = _count_label(
        pending_count,
        "tarefa pendente",
        "tarefas pendentes",
        "Nenhuma tarefa pendente",
    )

    st.html('<div class="sidebar-divider"></div>')
    st.html('<div class="status-title">Situação</div>')
    st.html(
        f"""
        <div class="status-item">
            ○ {document_count} {document_label}
        </div>

        <div class="status-item">
            ○ {escape(data_label)}
        </div>

        <div class="status-item">
            ○ {escape(task_label)}
        </div>
        """
    )

def process_uploaded_files(uploaded_files) -> None:
    if not uploaded_files:
        return

    existing_names = {
        document["name"]
        for document in st.session_state.processed_documents
    }
    added_new_file = False

    for uploaded_file in uploaded_files:
        # Esse nome de arquivo já está na sessão.
        if uploaded_file.name in existing_names:
            continue

        try:
            document = ingest_file(uploaded_file)
        except DocumentIngestionError as error:
            st.error(f"Não foi possível processar {uploaded_file.name}: {error}")
            continue

        st.session_state.processed_documents.append(document)
        existing_names.add(uploaded_file.name)
        added_new_file = True

    if added_new_file:
        ensure_tasks_synced()
        st.rerun()

def _render_source_list() -> None:
    if not st.session_state.processed_documents:
        st.html(
            """
            <div class="source-empty">
                <div class="source-empty-title">
                    Nenhuma fonte ainda
                </div>

                <div class="source-empty-text">
                    Envie um documento para começar.
                </div>
            </div>
            """
        )
        return

    for source in st.session_state.processed_documents:
        availability = "Disponível para a IA"

        if source.get("warning"):
            availability = "Precisa de atenção"

        st.html(
            f"""
            <div class="source-card">
                <div class="source-name">
                    {escape(source["name"])}
                </div>

                <div class="source-type">
                    {escape(source["type"])} · {availability}
                </div>
            </div>
            """
        )

def _count_label(count: int, singular: str, plural: str, empty: str) -> str:
    if count == 0:
        return empty

    noun = singular if count == 1 else plural
    return f"{count} {noun}"
