from html import escape

import streamlit as st

from src.ai.ai_service import answer_without_model, investigate_with_sources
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
            pieces.append(
                assistant_message_html(message["content"], message.get("sources", []))
            )

    pieces.append("</div>")
    st.html("".join(pieces))

def user_message_html(content: str) -> str:
    safe_content = escape(str(content))
    return (
        '<div class="message-row message-row-user">'
        f'<div class="message-user">{safe_content}</div>'
        "</div>"
    )

def assistant_message_html(content: str, sources: list[dict] | None = None) -> str:
    return (
        '<div class="message-row message-row-assistant">'
        '<div class="message-assistant">'
        f"{render_markdown(str(content))}"
        f"{sources_html(sources or [])}"
        "</div>"
        "</div>"
    )


SOURCE_PREVIEW_CHARS = 280


def sources_html(sources: list[dict]) -> str:
    # Mostra o que foi enviado ao modelo, para a pessoa conferir a resposta.
    if not sources:
        return ""

    items = []
    for source in sources:
        text = " ".join(str(source.get("content", "")).split())
        if len(text) > SOURCE_PREVIEW_CHARS:
            text = text[:SOURCE_PREVIEW_CHARS].rstrip() + "…"
        items.append(
            "<li>"
            f'<span class="source-label">{escape(str(source.get("label", "")))}</span>'
            f'<span class="source-text">{escape(text)}</span>'
            "</li>"
        )

    return (
        '<details class="message-sources">'
        f"<summary>Trechos usados ({len(sources)})</summary>"
        f"<ul>{''.join(items)}</ul>"
        "</details>"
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
    answer, sources = generate_assistant_response(prompt)
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
        }
    )
    st.rerun()

def generate_assistant_response(question: str) -> tuple[str, list[dict]]:
    documents = list(st.session_state.processed_documents)
    direct_answer = answer_without_model(documents)

    if direct_answer is not None:
        return direct_answer, []

    try:
        with st.spinner("Investigando suas fontes..."):
            result = investigate_with_sources(question, documents, generate_response)
    except Exception as error:
        return (
            "Não consegui concluir a investigação "
            "porque houve um erro ao conectar com o modelo.\n\n"
            f"Erro: `{error}`"
        ), []

    sources = [
        {"label": item.reference, "content": item.content}
        for item in result.evidence
    ]
    return result.answer, sources
