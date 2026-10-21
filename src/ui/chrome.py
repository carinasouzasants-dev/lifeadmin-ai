from html import escape

import streamlit as st


def render_workspace_header(title: str, subtitle: str) -> None:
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
