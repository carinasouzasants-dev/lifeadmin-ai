from html import escape

import streamlit as st

from src.data.service import format_number, summarize_dataframe
from src.documents.service import is_dataset
from src.ui.chrome import render_empty_state, render_workspace_header

def render_data() -> None:
    render_workspace_header(
        title="Dados",
        subtitle="Explore as planilhas enviadas ao LifeAdmin.",
    )

    datasets = [
        document
        for document in st.session_state.processed_documents
        if is_dataset(document)
    ]

    if not datasets:
        render_empty_state("Nenhuma planilha foi enviada ainda.")
        return

    for dataset in datasets:
        render_dataset(dataset)

def render_dataset(dataset: dict) -> None:
    name = escape(dataset["name"])
    file_type = escape(dataset["type"])
    content = dataset["content"]

    st.html(
        f"""
        <div class="data-card">
            <div class="data-card-title">
                {name}
            </div>

            <div class="data-card-subtitle">
                {file_type} · Disponível para a IA
            </div>
        </div>
        """
    )

    if not hasattr(content, "shape"):
        st.warning("Esta planilha não pôde ser exibida como tabela.")
        return

    rows, columns = content.shape
    summary = summarize_dataframe(content)

    st.caption(f"{rows} linhas · {columns} colunas")
    _render_numeric_cards(summary)
    _render_breakdown(summary)
    st.dataframe(content, width="stretch", hide_index=True)

def _render_numeric_cards(summary) -> None:
    if not summary.numeric:
        st.html(
            """
            <div class="data-card">
                <div class="data-card-title">Sem resumo numérico</div>
                <div class="data-card-subtitle">
                    Esta planilha não tem colunas numéricas para somar.
                </div>
            </div>
            """
        )
        return

    for column in summary.numeric:
        st.html(
            f"""
            <div class="data-card">
                <div class="data-card-title">{escape(column.column)}</div>
                <div class="data-card-subtitle">
                    Calculado na planilha inteira · {column.count} valores
                </div>
                <div class="status-item">Soma · {format_number(column.total)}</div>
                <div class="status-item">Média · {format_number(column.mean)}</div>
                <div class="status-item">Mínimo · {format_number(column.minimum)}</div>
                <div class="status-item">Máximo · {format_number(column.maximum)}</div>
            </div>
            """
        )

def _render_breakdown(summary) -> None:
    if not summary.breakdown:
        return

    rows = "".join(
        "<div class=\"status-item\">"
        f"{escape(item.category)} · {format_number(item.total)}"
        "</div>"
        for item in summary.breakdown
    )
    title = (
        f"{summary.breakdown_value_column} por "
        f"{summary.breakdown_category_column}"
    )

    st.html(
        f"""
        <div class="data-card">
            <div class="data-card-title">{escape(title)}</div>
            <div class="data-card-subtitle">
                Maiores categorias · calculado em Python
            </div>
            {rows}
        </div>
        """
    )
