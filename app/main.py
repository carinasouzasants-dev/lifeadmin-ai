from html import escape
from pathlib import Path
import sys

import streamlit as st


# ============================================================
# Project setup
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.ai.gemini_client import generate_response
from src.documents.document_router import read_document


# ============================================================
# Configuration
# ============================================================

PAGE_TITLE = "LifeAdmin AI"
PAGE_ICON = "✦"

WORKSPACES = (
    "Overview",
    "Documents",
    "Data",
    "Tasks",
)

SUPPORTED_FILE_TYPES = [
    "txt",
    "pdf",
    "csv",
    "xlsx",
]


# ============================================================
# Page configuration
# ============================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# Session state
# ============================================================

def initialize_session_state() -> None:
    """Initialize the application session state."""

    defaults = {
        "processed_documents": [],
        "messages": [],
        "active_workspace": "Overview",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ============================================================
# Styling
# ============================================================

def inject_styles() -> None:
    """Inject the application's global CSS."""

    st.html(
        """
        <style>

        /* ====================================================
           GLOBAL
           ==================================================== */

        .stApp {
            background: #0b0b10;
            color: #f5f3f7;
        }

        [data-testid="stAppViewContainer"] {
            background: #0b0b10;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 100%;
            padding-top: 1rem;
            padding-bottom: 7rem;
        }


        /* ====================================================
           SIDEBAR
           ==================================================== */

        [data-testid="stSidebar"] {
            background: #101017;
            border-right: 1px solid #292731;
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
        }

        .brand-title {
            color: #f7f4fa;
            font-size: 1.28rem;
            font-weight: 700;
            letter-spacing: -0.025em;
        }

        .brand-subtitle {
            margin-top: 0.3rem;
            color: #918d9d;
            font-size: 0.8rem;
        }

        .sidebar-divider {
            height: 1px;
            margin: 1.8rem 0 1.4rem;
            background: #292731;
        }

        .sidebar-section {
            margin-bottom: 0.7rem;
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }


        /* ====================================================
           BUTTONS
           ==================================================== */

        .stButton > button {
            min-height: 38px;
            background: #17161e;
            color: #e9e5ed;
            border: 1px solid #2a2732;
            border-radius: 9px;
            transition: all 0.15s ease;
        }

        .stButton > button:hover {
            background: #1d1b25;
            color: #ffffff;
            border-color: #9b5fc4;
        }


        /* ====================================================
           SOURCES
           ==================================================== */

        .sources-heading {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.25rem;
        }

        .sources-title {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }

        .sources-count {
            color: #7f7a88;
            font-size: 0.7rem;
        }

        .sources-description {
            margin-bottom: 0.9rem;
            color: #817c8b;
            font-size: 0.72rem;
            line-height: 1.45;
        }

        .source-card {
            margin-top: 0.5rem;
            padding: 0.7rem 0.75rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 9px;
        }

        .source-name {
            color: #e7e3eb;
            font-size: 0.76rem;
            font-weight: 600;
            line-height: 1.35;
            word-break: break-word;
        }

        .source-type {
            margin-top: 0.2rem;
            color: #77727f;
            font-size: 0.66rem;
        }

        .source-empty {
            margin-top: 0.5rem;
            padding: 0.9rem 0.7rem;
            background: #15141b;
            border: 1px dashed #302d38;
            border-radius: 9px;
            text-align: center;
        }

        .source-empty-title {
            color: #aaa5b2;
            font-size: 0.75rem;
            font-weight: 600;
        }

        .source-empty-text {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.67rem;
            line-height: 1.4;
        }


        /* ====================================================
           FILE UPLOADER
           ==================================================== */

        [data-testid="stFileUploader"] {
            padding: 0.25rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 10px;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: #17161e;
            border: 1px dashed #373340;
            border-radius: 8px;
        }


        /* ====================================================
           CHAT
           ==================================================== */

        .chat-welcome {
            width: min(850px, 88vw);
            margin: 0 auto;
            padding-top: 145px;
            text-align: center;
        }

        .chat-title {
            color: #f6f3f8;
            font-size: 1.72rem;
            font-weight: 700;
            line-height: 1.25;
            letter-spacing: -0.04em;
        }

        .chat-subtitle {
            max-width: 650px;
            margin: 0.75rem auto 0;
            color: #928e9d;
            font-size: 0.94rem;
            line-height: 1.6;
        }

        .conversation {
            width: min(850px, 88vw);
            margin: 0 auto;
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }

        .message-row {
            display: flex;
            width: 100%;
            margin: 0.8rem 0;
        }

        .message-row-user {
            justify-content: flex-end;
        }

        .message-row-assistant {
            justify-content: flex-start;
        }

        .message-user {
            display: inline-block;
            width: fit-content;
            max-width: min(620px, 72%);
            padding: 0.58rem 0.95rem;
            background: #9b5fc4;
            color: #ffffff;
            border-radius: 19px 19px 5px 19px;
            font-size: 0.94rem;
            line-height: 1.45;
            overflow-wrap: anywhere;
            box-shadow: 0 5px 18px rgba(155, 95, 196, 0.16);
        }

        .message-assistant {
            display: inline-block;
            max-width: 760px;
            padding: 0.35rem 0;
            color: #eeeaf2;
            font-size: 0.94rem;
            line-height: 1.55;
            overflow-wrap: anywhere;
        }

        .message-assistant p {
            margin: 0 0 0.65rem;
        }

        .message-assistant p:last-child {
            margin-bottom: 0;
        }


        /* ====================================================
           CHAT INPUT
           ==================================================== */

        [data-testid="stChatInput"] {
            width: min(820px, 88vw);
            margin-right: auto;
            margin-left: auto;
        }

        [data-testid="stChatInput"] > div {
            background: #17161e;
            border: 1px solid #9b5fc4;
            border-radius: 16px;
            box-shadow:
                0 10px 35px rgba(0, 0, 0, 0.25),
                0 0 0 1px rgba(155, 95, 196, 0.08);
        }

        [data-testid="stChatInput"] textarea {
            color: #f5f3f7 !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: #85818e !important;
        }


        /* ====================================================
           WORKSPACE PAGES
           ==================================================== */

        .workspace-page {
            width: min(1000px, 88vw);
            margin: 0 auto;
            padding-top: 4.5rem;
            padding-bottom: 5rem;
        }

        .workspace-title {
            margin-bottom: 0.5rem;
            color: #f6f3f8;
            font-size: 2rem;
            font-weight: 700;
            line-height: 1.2;
            letter-spacing: -0.04em;
        }

        .workspace-subtitle {
            margin-bottom: 2rem;
            color: #928e9d;
            font-size: 0.92rem;
            line-height: 1.55;
        }

        .empty-workspace {
            padding: 2rem;
            background: #15141b;
            border: 1px dashed #302d38;
            border-radius: 12px;
            color: #817c8b;
            text-align: center;
        }


        /* ====================================================
           DOCUMENTS
           ==================================================== */

        .document-summary {
            margin-bottom: 0.8rem;
            padding: 1rem 1.1rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 12px;
        }

        .document-name {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 650;
        }

        .document-type {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.72rem;
        }

        .document-content {
            padding: 1rem;
            background: #111016;
            border: 1px solid #292631;
            border-radius: 10px;
            color: #c9c4cf;
            font-size: 0.82rem;
            line-height: 1.6;
            white-space: pre-wrap;
            overflow-x: auto;
        }


        /* ====================================================
           DATA
           ==================================================== */

        .data-card {
            margin-bottom: 1rem;
            padding: 1rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 12px;
        }

        .data-card-title {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 650;
        }

        .data-card-subtitle {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.72rem;
        }


        /* ====================================================
           STATUS
           ==================================================== */

        .status-title {
            margin-bottom: 0.7rem;
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }

        .status-item {
            margin: 0.55rem 0;
            color: #85808f;
            font-size: 0.75rem;
        }

        </style>
        """
    )


# ============================================================
# Helpers
# ============================================================

def content_to_text(content) -> str:
    """Convert supported document content into plain text."""

    if hasattr(content, "to_string"):
        return content.to_string(index=False)

    return str(content)


def build_document_context() -> str:
    """Build the context sent to the AI."""

    context_parts = []

    for source in st.session_state.processed_documents:
        content = content_to_text(source["content"])

        context_parts.append(
            f"SOURCE: {source['name']}\n\n"
            f"CONTENT:\n\n"
            f"{content}"
        )

    return "\n\n".join(context_parts)


def build_investigation_prompt(user_question: str) -> str:
    """Build the investigation prompt for Gemini."""

    document_context = build_document_context()

    return f"""
You are LifeAdmin AI, an intelligent personal
information investigation assistant.

Your job is to answer the user's question using
the provided sources.

IMPORTANT RULES:

1. Use the provided sources as the primary evidence.
2. Do not invent facts that are not present in the sources.
3. If the answer is explicitly present, answer it clearly.
4. If the information is not available, say that it
   cannot be determined from the provided sources.
5. Mention the relevant source when useful.
6. Keep the answer concise but informative.
7. Answer in the same language used by the user.

USER QUESTION:

{user_question}

AVAILABLE SOURCES:

{document_context}
""".strip()


# ============================================================
# Upload handling
# ============================================================

def process_uploaded_files(uploaded_files) -> None:
    """Read and store newly uploaded documents."""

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
            content = read_document(uploaded_file)

            document = {
                "name": uploaded_file.name,
                "type": uploaded_file.name.rsplit(".", 1)[-1].upper(),
                "content": content,
            }

            st.session_state.processed_documents.append(document)
            existing_names.add(uploaded_file.name)
            added_new_file = True

        except Exception as error:
            st.error(
                f"Could not process {uploaded_file.name}: {error}"
            )

    if added_new_file:
        st.rerun()


# ============================================================
# Sidebar
# ============================================================

def render_sidebar() -> None:
    """Render the application sidebar."""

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

    st.html(
        '<div class="sidebar-section">Workspace</div>'
    )

    navigation = [
        ("⌂  Overview", "Overview", "overview_button"),
        ("▣  Documents", "Documents", "documents_button"),
        ("◫  Data", "Data", "data_button"),
        ("✓  Tasks", "Tasks", "tasks_button"),
    ]

    for label, workspace, key in navigation:
        if st.button(
            label,
            width="stretch",
            key=key,
        ):
            st.session_state.active_workspace = workspace
            st.rerun()


def render_sources() -> None:
    """Render source upload and source list."""

    st.html('<div class="sidebar-divider"></div>')

    document_count = len(
        st.session_state.processed_documents
    )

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
        type=SUPPORTED_FILE_TYPES,
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="source_uploader",
    )

    process_uploaded_files(uploaded_files)

    if st.session_state.processed_documents:
        for source in st.session_state.processed_documents:
            st.html(
                f"""
                <div class="source-card">
                    <div class="source-name">
                        {escape(source["name"])}
                    </div>

                    <div class="source-type">
                        {escape(source["type"])} · Available to AI
                    </div>
                </div>
                """
            )

    else:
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


def render_status() -> None:
    """Render application status."""

    document_count = len(
        st.session_state.processed_documents
    )

    st.html('<div class="sidebar-divider"></div>')
    st.html('<div class="status-title">Status</div>')

    document_label = (
        "document"
        if document_count == 1
        else "documents"
    )

    st.html(
        f"""
        <div class="status-item">
            ○ {document_count} {document_label}
        </div>

        <div class="status-item">
            ○ No data
        </div>

        <div class="status-item">
            ○ No pending tasks
        </div>
        """
    )


# ============================================================
# Overview
# ============================================================

def render_overview() -> None:
    """Render the main AI conversation."""

    if st.session_state.messages:
        render_conversation()
    else:
        render_chat_welcome()

    handle_chat_input()


def render_chat_welcome() -> None:
    """Render the initial chat state."""

    st.html(
        """
        <div class="chat-welcome">
            <div class="chat-title">
                What would you like to investigate?
            </div>

            <div class="chat-subtitle">
                Ask LifeAdmin about your documents,
                data, expenses, deadlines or anything
                that needs your attention.
            </div>
        </div>
        """
    )


def render_conversation() -> None:
    """Render all messages in the current conversation."""

    st.html('<div class="conversation">')

    for message in st.session_state.messages:
        if message["role"] == "user":
            render_user_message(message["content"])
        else:
            render_assistant_message(message["content"])

    st.html("</div>")


def render_user_message(content: str) -> None:
    """Render a user message."""

    safe_content = escape(str(content))

    st.html(
        f"""
        <div class="message-row message-row-user">
            <div class="message-user">
                {safe_content}
            </div>
        </div>
        """
    )


def render_assistant_message(content: str) -> None:
    """Render an assistant message."""

    paragraphs = str(content).split("\n\n")
    formatted_paragraphs = []

    for paragraph in paragraphs:
        safe_paragraph = escape(paragraph).replace(
            "\n",
            "<br>",
        )

        formatted_paragraphs.append(
            f"<p>{safe_paragraph}</p>"
        )

    formatted_content = "".join(formatted_paragraphs)

    st.html(
        f"""
        <div class="message-row message-row-assistant">
            <div class="message-assistant">
                {formatted_content}
            </div>
        </div>
        """
    )


def handle_chat_input() -> None:
    """Handle user questions and generate AI responses."""

    prompt = st.chat_input(
        "Ask LifeAdmin AI anything...",
        key="lifeadmin_chat_input",
        width="stretch",
    )

    if not prompt:
        return

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    assistant_response = generate_assistant_response(prompt)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response,
        }
    )

    st.rerun()


def generate_assistant_response(prompt: str) -> str:
    """Generate an answer for the user's question."""

    if not st.session_state.processed_documents:
        return (
            "I don't have any sources yet. "
            "Upload a document or dataset so I can "
            "investigate your information."
        )

    investigation_prompt = build_investigation_prompt(prompt)

    try:
        with st.spinner("Investigating your sources..."):
            return generate_response(investigation_prompt)

    except Exception as error:
        return (
            "I couldn't complete the investigation "
            "because an error occurred while "
            "connecting to the AI model.\n\n"
            f"Error: `{error}`"
        )


# ============================================================
# Documents
# ============================================================

def render_documents() -> None:
    """Render the document management workspace."""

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
        render_empty_state(
            "No documents have been uploaded yet."
        )
        return

    for document in documents:
        render_document(document)


def render_document(document: dict) -> None:
    """Render a single document."""

    name = escape(document["name"])
    file_type = escape(document["type"])
    content = escape(
        content_to_text(document["content"])
    )

    st.html(
        f"""
        <div class="document-summary">
            <div class="document-name">
                {name}
            </div>

            <div class="document-type">
                {file_type} · Available to AI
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


# ============================================================
# Data
# ============================================================

def render_data() -> None:
    """Render the structured data workspace."""

    render_workspace_header(
        title="Data",
        subtitle=(
            "Explore structured datasets uploaded to "
            "LifeAdmin AI."
        ),
    )

    datasets = [
        document
        for document in st.session_state.processed_documents
        if document["type"] in {"CSV", "XLSX"}
    ]

    if not datasets:
        render_empty_state(
            "No structured datasets have been uploaded yet."
        )
        return

    for dataset in datasets:
        render_dataset(dataset)


def render_dataset(dataset: dict) -> None:
    """Render a structured dataset preview."""

    name = escape(dataset["name"])
    file_type = escape(dataset["type"])

    st.html(
        f"""
        <div class="data-card">
            <div class="data-card-title">
                {name}
            </div>

            <div class="data-card-subtitle">
                {file_type} · Available to AI
            </div>
        </div>
        """
    )

    content = dataset["content"]

    if hasattr(content, "shape"):
        rows, columns = content.shape

        st.caption(
            f"{rows} rows · {columns} columns"
        )

        st.dataframe(
            content,
            width="stretch",
            hide_index=True,
        )

    else:
        st.warning(
            "This dataset could not be displayed as a table."
        )


# ============================================================
# Tasks
# ============================================================

def render_tasks() -> None:
    """Render the task workspace."""

    render_workspace_header(
        title="Tasks",
        subtitle=(
            "LifeAdmin tasks, deadlines and pending actions "
            "will live here."
        ),
    )

    render_empty_state(
        "Tasks workspace coming next."
    )


# ============================================================
# Workspace helpers
# ============================================================

def render_workspace_header(
    title: str,
    subtitle: str,
) -> None:
    """Render a workspace page header."""

    st.html(
        f"""
        <div class="workspace-page">
            <div class="workspace-title">
                {escape(title)}
            </div>

            <div class="workspace-subtitle">
                {escape(subtitle)}
            </div>
        </div>
        """
    )


def render_empty_state(message: str) -> None:
    """Render an empty workspace state."""

    st.html(
        f"""
        <div class="workspace-page">
            <div class="empty-workspace">
                {escape(message)}
            </div>
        </div>
        """
    )


# ============================================================
# Workspace router
# ============================================================

def render_active_workspace() -> None:
    """Render the currently selected workspace."""

    active_workspace = st.session_state.active_workspace

    if active_workspace == "Overview":
        render_overview()

    elif active_workspace == "Documents":
        render_documents()

    elif active_workspace == "Data":
        render_data()

    elif active_workspace == "Tasks":
        render_tasks()


# ============================================================
# Application
# ============================================================

initialize_session_state()
inject_styles()
render_sidebar()
render_active_workspace()