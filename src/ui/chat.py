from html import escape

import streamlit as st

from src.ai.ai_service import answer_without_model, investigate
from src.ai.gemini_client import generate_response
from src.ui.markdown import render_markdown

def render_overview() -> None:
    if st.session_state.messages:
        render_conversation()
    else:
        render_chat_welcome()

    handle_chat_input()

def render_chat_welcome() -> None:
    st.html(
        """
        <div class="chat-welcome">
            <div class="chat-title">
                O que você quer investigar?
            </div>

            <div class="chat-subtitle">
                Pergunte ao LifeAdmin sobre seus documentos,
                dados, contas, prazos ou qualquer coisa
                que precise da sua atenção.
            </div>
        </div>
        """
    )

def render_conversation() -> None:
    # Um bloco só de HTML, para as mensagens ficarem na coluna do centro.
    pieces = ["<div class='conversation'>"]

    for message in st.session_state.messages:
        if message["role"] == "user":
            pieces.append(user_message_html(message["content"]))
        else:
            pieces.append(assistant_message_html(message["content"]))

    pieces.append("</div>")
    st.html("".join(pieces))

def user_message_html(content: str) -> str:
    safe_content = escape(str(content))
    return (
        '<div class="message-row message-row-user">'
        f'<div class="message-user">{safe_content}</div>'
        "</div>"
    )

def assistant_message_html(content: str) -> str:
    return (
        '<div class="message-row message-row-assistant">'
        f'<div class="message-assistant">{render_markdown(str(content))}</div>'
        "</div>"
    )

def handle_chat_input() -> None:
    prompt = st.chat_input(
        "Pergunte qualquer coisa ao LifeAdmin...",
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
    documents = list(st.session_state.processed_documents)
    direct_answer = answer_without_model(documents)

    if direct_answer is not None:
        return direct_answer

    try:
        with st.spinner("Investigando suas fontes..."):
            return investigate(question, documents, generate_response)
    except Exception as error:
        return (
            "Não consegui concluir a investigação "
            "porque houve um erro ao conectar com o modelo.\n\n"
            f"Erro: `{error}`"
        )
