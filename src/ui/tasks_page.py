from html import escape

import streamlit as st

from src.tasks.service import confirmed_tasks, pending_tasks, set_task_status
from src.ui.chrome import render_empty_state, render_workspace_header
from src.ui.state import ensure_tasks_synced

def render_tasks() -> None:
    ensure_tasks_synced()

    render_workspace_header(
        title="Tarefas",
        subtitle=(
            "Prazos encontrados nas fontes ficam como sugestão "
            "até você confirmar."
        ),
    )

    suggested = pending_tasks(st.session_state.tasks)
    confirmed = confirmed_tasks(st.session_state.tasks)

    if not suggested and not confirmed:
        if st.session_state.tasks:
            message = "Nenhuma tarefa aberta. Sugestão dispensada continua dispensada."
        else:
            message = (
                "Ainda não há tarefas. Envie um documento que mencione um prazo "
                "e confirme a sugestão aqui."
            )

        render_empty_state(message)
        return

    if suggested:
        _render_section("Sugeridas", suggested, confirmable=True)

    if confirmed:
        _render_section("Confirmadas", confirmed, confirmable=False)

def _render_section(title: str, tasks: list[dict], confirmable: bool) -> None:
    st.html(f'<div class="sidebar-section">{escape(title)}</div>')

    for task in tasks:
        _render_task(task, confirmable)

def _render_task(task: dict, confirmable: bool) -> None:
    state = (
        "inferido do documento · aguardando confirmação"
        if confirmable
        else "inferido do documento · confirmado por você"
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

    with st.expander(f"Evidência · {task['source_name']}", expanded=False):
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
            "Confirmar",
            key=f"confirm_{task['id']}",
            width="stretch",
        ):
            _update(task["id"], "confirmed")

    with dismiss:
        if st.button(
            "Dispensar",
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
