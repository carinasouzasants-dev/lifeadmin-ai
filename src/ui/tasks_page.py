from html import escape

import streamlit as st

from src.tasks.service import confirmed_tasks, pending_tasks, set_task_status
from src.ui.chrome import render_empty_state, render_workspace_header
from src.ui.state import ensure_tasks_synced


def render_tasks() -> None:
    """Render suggested deadlines and the ones the user confirmed."""

    ensure_tasks_synced()

    render_workspace_header(
        title="Tasks",
        subtitle=(
            "Deadlines found in your sources stay as suggestions "
            "until you confirm them."
        ),
    )

    suggested = pending_tasks(st.session_state.tasks)
    confirmed = confirmed_tasks(st.session_state.tasks)

    if not suggested and not confirmed:
        if st.session_state.tasks:
            message = "No open tasks. Dismissed suggestions stay dismissed."
        else:
            message = (
                "No tasks yet. Upload a document that mentions a deadline, "
                "then confirm the suggestion here."
            )

        render_empty_state(message)
        return

    if suggested:
        _render_section("Suggested", suggested, confirmable=True)

    if confirmed:
        _render_section("Confirmed", confirmed, confirmable=False)


def _render_section(title: str, tasks: list[dict], confirmable: bool) -> None:
    st.html(f'<div class="sidebar-section">{escape(title)}</div>')

    for task in tasks:
        _render_task(task, confirmable)


def _render_task(task: dict, confirmable: bool) -> None:
    state = (
        "inferred from the document · waiting for confirmation"
        if confirmable
        else "inferred from the document · confirmed by you"
    )

    st.html(
        f"""
        <div class="document-summary">
            <div class="document-name">{escape(task["title"])}</div>
            <div class="document-type">
                {escape(task["source_name"])} · {state}
            </div>
        </div>
        """
    )

    with st.expander(f"Evidence · {task['source_name']}", expanded=False):
        st.html(
            f"""
            <div class="document-content">
                {escape(task["evidence"])}
            </div>
            """
        )

    if not confirmable:
        return

    confirm, dismiss = st.columns(2)

    with confirm:
        if st.button(
            "Confirm",
            key=f"confirm_{task['id']}",
            width="stretch",
        ):
            _update(task["id"], "confirmed")

    with dismiss:
        if st.button(
            "Dismiss",
            key=f"dismiss_{task['id']}",
            width="stretch",
        ):
            _update(task["id"], "dismissed")


def _update(task_id: str, status: str) -> None:
    st.session_state.tasks = set_task_status(
        list(st.session_state.tasks),
        task_id,
        status,
    )
    st.rerun()
