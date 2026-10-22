import streamlit as st

from src.tasks.service import sync_tasks

def initialize_session_state() -> None:
    defaults = {
        "processed_documents": [],
        "messages": [],
        "active_workspace": "Overview",
        "tasks": [],
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def ensure_tasks_synced() -> None:
    # Arquivo novo pode gerar sugestão. Decisão antiga fica como está.
    st.session_state.tasks = sync_tasks(
        list(st.session_state.processed_documents),
        list(st.session_state.tasks),
    )
