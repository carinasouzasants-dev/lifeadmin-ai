from html import escape

import streamlit as st

from src.data.service import format_number, summarize_dataframe
from src.documents.service import is_dataset
from src.ui.chrome import render_empty_state, render_workspace_header


def render_data() -> None:
    """Render the structured data workspace."""

    render_workspace_header(
        title="Data",
        subtitle="Explore structured datasets uploaded to LifeAdmin AI.",
    )

    datasets = [
        document
        for document in st.session_state.processed_documents
        if is_dataset(document)
    ]

    if not datasets:
        render_empty_state("No structured datasets have been uploaded yet.")
        return

    for dataset in datasets:
        render_dataset(dataset)


def render_dataset(dataset: dict) -> None:
    """Render one table, its calculated profile and the rows."""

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
                {file_type} · Available to AI
            </div>
        </div>
        """
    )

    if not hasattr(content, "shape"):
        st.warning("This dataset could not be displayed as a table.")
        return

    rows, columns = content.shape
    summary = summarize_dataframe(content)

    st.caption(f"{rows} rows · {columns} columns")
    _render_numeric_cards(summary)
    _render_breakdown(summary)
    st.dataframe(content, width="stretch", hide_index=True)


def _render_numeric_cards(summary) -> None:
    if not summary.numeric:
        st.html(
            """
            <div class="data-card">
                <div class="data-card-title">No numeric summary</div>
                <div class="data-card-subtitle">
                    This dataset has no numeric columns to aggregate.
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
                    Calculated from the full dataset · {column.count} values
                </div>
                <div class="status-item">Sum · {format_number(column.total)}</div>
                <div class="status-item">Mean · {format_number(column.mean)}</div>
                <div class="status-item">Min · {format_number(column.minimum)}</div>
                <div class="status-item">Max · {format_number(column.maximum)}</div>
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
        f"{summary.breakdown_value_column} by "
        f"{summary.breakdown_category_column}"
    )

    st.html(
        f"""
        <div class="data-card">
            <div class="data-card-title">{escape(title)}</div>
            <div class="data-card-subtitle">
                Top categories · calculated in Python
            </div>
            {rows}
        </div>
        """
    )
