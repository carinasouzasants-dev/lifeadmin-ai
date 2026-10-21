import streamlit as st

from src.ui.chat import render_overview
from src.ui.data_page import render_data
from src.ui.documents_page import render_documents
from src.ui.tasks_page import render_tasks


def render_active_workspace() -> None:
    """Render the workspace selected in the sidebar."""

    active_workspace = st.session_state.active_workspace

    if active_workspace == "Overview":
        render_overview()
    elif active_workspace == "Documents":
        render_documents()
    elif active_workspace == "Data":
        render_data()
    elif active_workspace == "Tasks":
        render_tasks()
