from html import escape

import streamlit as st

from src.ai.ai_service import answer_without_model, investigate
from src.ai.gemini_client import generate_response
from src.ui.markdown import render_markdown


def render_overview() -> None:
    """Render the main investigation conversation."""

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
    """Render all messages inside the centered conversation column."""

    pieces = ["<div class='conversation'>"]

    for message in st.session_state.messages:
        if message["role"] == "user":
            pieces.append(user_message_html(message["content"]))
        else:
            pieces.append(assistant_message_html(message["content"]))

    pieces.append("</div>")
    st.html("".join(pieces))


def user_message_html(content: str) -> str:
    """Render a user message as plain text."""

    safe_content = escape(str(content))
    return (
        '<div class="message-row message-row-user">'
        f'<div class="message-user">{safe_content}</div>'
        "</div>"
    )


def assistant_message_html(content: str) -> str:
    """Render an assistant message, including bold and lists."""

    return (
        '<div class="message-row message-row-assistant">'
        f'<div class="message-assistant">{render_markdown(str(content))}</div>'
        "</div>"
    )


def handle_chat_input() -> None:
    """Store the question and append the investigation answer."""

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
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": generate_assistant_response(prompt),
        }
    )
    st.rerun()


def generate_assistant_response(question: str) -> str:
    """Answer from the current sources, or explain why that is not possible."""

    documents = list(st.session_state.processed_documents)
    direct_answer = answer_without_model(documents)

    if direct_answer is not None:
        return direct_answer

    try:
        with st.spinner("Investigating your sources..."):
            return investigate(question, documents, generate_response)
    except Exception as error:
        return (
            "I couldn't complete the investigation "
            "because an error occurred while "
            "connecting to the AI model.\n\n"
            f"Error: `{error}`"
        )
