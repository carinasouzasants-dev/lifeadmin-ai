from html import escape

import streamlit as st

from src.documents.router import SUPPORTED_EXTENSIONS
from src.documents.service import DocumentIngestionError, ingest_file, is_dataset
from src.tasks.service import pending_tasks
from src.ui.state import ensure_tasks_synced


def render_sidebar() -> None:
    """Render navigation, uploads and session status."""

    ensure_tasks_synced()

    with st.sidebar:
        render_brand()
        render_workspace_navigation()
        render_sources()
        render_status()


def render_brand() -> None:
    """Render the LifeAdmin brand."""

    st.html(
        """
        <div>
            <div class="brand-title">✦ LifeAdmin</div>
            <div class="brand-subtitle">AI workspace</div>
        </div>
        """
    )
    st.html('<div class="sidebar-divider"></div>')


def render_workspace_navigation() -> None:
    """Render workspace navigation buttons."""

    st.html('<div class="sidebar-section">Workspace</div>')

    navigation = [
        ("⌂  Overview", "Overview", "overview_button"),
        ("▣  Documents", "Documents", "documents_button"),
        ("◫  Data", "Data", "data_button"),
        ("✓  Tasks", "Tasks", "tasks_button"),
    ]

    for label, workspace, key in navigation:
        if st.button(label, width="stretch", key=key):
            st.session_state.active_workspace = workspace
            st.rerun()


def render_sources() -> None:
    """Render source upload and the list of sources in this session."""

    st.html('<div class="sidebar-divider"></div>')

    document_count = len(st.session_state.processed_documents)

    st.html(
        f"""
        <div class="sources-heading">
            <div class="sources-title">Sources</div>
            <div class="sources-count">{document_count}</div>
        </div>

        <div class="sources-description">
            Upload documents and datasets for LifeAdmin
            to investigate.
        </div>
        """
    )

    uploaded_files = st.file_uploader(
        "Upload sources",
        type=list(SUPPORTED_EXTENSIONS),
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="source_uploader",
    )
    process_uploaded_files(uploaded_files)
    _render_source_list()


def render_status() -> None:
    """Render document, dataset and pending-task counts."""

    document_count = len(st.session_state.processed_documents)
    dataset_count = sum(
        1
        for document in st.session_state.processed_documents
        if is_dataset(document)
    )
    pending_count = len(pending_tasks(st.session_state.tasks))
    document_label = "document" if document_count == 1 else "documents"
    data_label = _count_label(dataset_count, "dataset", "datasets", "No data")
    task_label = _count_label(
        pending_count,
        "pending task",
        "pending tasks",
        "No pending tasks",
    )

    st.html('<div class="sidebar-divider"></div>')
    st.html('<div class="status-title">Status</div>')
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
    """Read new uploads into the session and skip names already stored."""

    if not uploaded_files:
        return

    existing_names = {
        document["name"]
        for document in st.session_state.processed_documents
    }
    added_new_file = False

    for uploaded_file in uploaded_files:
        if uploaded_file.name in existing_names:
            continue

        try:
            document = ingest_file(uploaded_file)
        except DocumentIngestionError as error:
            st.error(f"Could not process {uploaded_file.name}: {error}")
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
                    No sources yet
                </div>

                <div class="source-empty-text">
                    Upload a document to start investigating.
                </div>
            </div>
            """
        )
        return

    for source in st.session_state.processed_documents:
        availability = "Available to AI"

        if source.get("warning"):
            availability = "Needs attention"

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
