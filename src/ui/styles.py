import streamlit as st

def inject_styles() -> None:
    st.html(
        """
        <style>

        /* ====================================================
           GERAL
           ==================================================== */

        .stApp {
            background: #0b0b10;
            color: #f5f3f7;
        }

        [data-testid="stAppViewContainer"] {
            background: #0b0b10;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 100%;
            padding-top: 1rem;
            padding-bottom: 7rem;
        }

        /* ====================================================
           BARRA LATERAL
           ==================================================== */

        [data-testid="stSidebar"] {
            background: #101017;
            border-right: 1px solid #292731;
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
        }

        .brand-title {
            color: #f7f4fa;
            font-size: 1.28rem;
            font-weight: 700;
            letter-spacing: -0.025em;
        }

        .brand-subtitle {
            margin-top: 0.3rem;
            color: #918d9d;
            font-size: 0.8rem;
        }

        .sidebar-divider {
            height: 1px;
            margin: 1.8rem 0 1.4rem;
            background: #292731;
        }

        .sidebar-section {
            margin-bottom: 0.7rem;
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }

        /* ====================================================
           BOTOES
           ==================================================== */

        .stButton > button {
            min-height: 38px;
            background: #17161e;
            color: #e9e5ed;
            border: 1px solid #2a2732;
            border-radius: 9px;
            transition: all 0.15s ease;
        }

        .stButton > button:hover {
            background: #1d1b25;
            color: #ffffff;
            border-color: #9b5fc4;
        }

        /* ====================================================
           FONTES
           ==================================================== */

        .sources-heading {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.25rem;
        }

        .sources-title {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }

        .sources-count {
            color: #7f7a88;
            font-size: 0.7rem;
        }

        .sources-description {
            margin-bottom: 0.9rem;
            color: #817c8b;
            font-size: 0.72rem;
            line-height: 1.45;
        }

        .source-card {
            margin-top: 0.5rem;
            padding: 0.7rem 0.75rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 9px;
        }

        .source-name {
            color: #e7e3eb;
            font-size: 0.76rem;
            font-weight: 600;
            line-height: 1.35;
            word-break: break-word;
        }

        .source-type {
            margin-top: 0.2rem;
            color: #77727f;
            font-size: 0.66rem;
        }

        .source-empty {
            margin-top: 0.5rem;
            padding: 0.9rem 0.7rem;
            background: #15141b;
            border: 1px dashed #302d38;
            border-radius: 9px;
            text-align: center;
        }

        .source-empty-title {
            color: #aaa5b2;
            font-size: 0.75rem;
            font-weight: 600;
        }

        .source-empty-text {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.67rem;
            line-height: 1.4;
        }

        /* ====================================================
           ENVIO DE ARQUIVO
           ==================================================== */

        [data-testid="stFileUploader"] {
            padding: 0.25rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 10px;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: #17161e;
            border: 1px dashed #373340;
            border-radius: 8px;
        }

        /* ====================================================
           CHAT
           ==================================================== */

        .chat-welcome {
            width: min(850px, 88vw);
            margin: 0 auto;
            padding-top: 145px;
            text-align: center;
        }

        .chat-title {
            color: #f6f3f8;
            font-size: 1.72rem;
            font-weight: 700;
            line-height: 1.25;
            letter-spacing: -0.04em;
        }

        .chat-subtitle {
            max-width: 650px;
            margin: 0.75rem auto 0;
            color: #928e9d;
            font-size: 0.94rem;
            line-height: 1.6;
        }

        .conversation {
            width: min(850px, 88vw);
            margin: 0 auto;
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }

        .message-row {
            display: flex;
            width: 100%;
            margin: 0.8rem 0;
        }

        .message-row-user {
            justify-content: flex-end;
        }

        .message-row-assistant {
            justify-content: flex-start;
        }

        .message-user {
            display: inline-block;
            width: fit-content;
            max-width: min(620px, 72%);
            padding: 0.58rem 0.95rem;
            background: #9b5fc4;
            color: #ffffff;
            border-radius: 19px 19px 5px 19px;
            font-size: 0.94rem;
            line-height: 1.45;
            overflow-wrap: anywhere;
            box-shadow: 0 5px 18px rgba(155, 95, 196, 0.16);
        }

        .message-assistant {
            display: inline-block;
            max-width: 760px;
            padding: 0.35rem 0;
            color: #eeeaf2;
            font-size: 0.94rem;
            line-height: 1.55;
            overflow-wrap: anywhere;
        }

        .message-assistant p,
        .message-assistant ul {
            margin: 0 0 0.85rem;
        }

        .message-assistant p:last-child,
        .message-assistant ul:last-child {
            margin-bottom: 0;
        }

        .message-assistant strong {
            color: #f7f4fa;
            font-weight: 700;
        }

        .message-assistant ul {
            padding-left: 1.15rem;
        }

        .message-assistant li {
            margin: 0.55rem 0;
        }

        .message-sources {
            margin-top: 0.9rem;
            padding: 0.55rem 0.8rem;
            border: 1px solid #2a2433;
            border-radius: 10px;
            background: #14121a;
            font-size: 0.85rem;
        }

        .message-sources summary {
            cursor: pointer;
            color: #c88ae8;
            font-weight: 600;
        }

        .message-sources ul {
            margin: 0.6rem 0 0;
            padding-left: 1rem;
        }

        .message-sources .source-label {
            display: block;
            color: #f7f4fa;
            font-weight: 600;
        }

        .message-sources .source-text {
            display: block;
            color: #aaa3b5;
        }

        .message-assistant li::marker {
            color: #9b5fc4;
        }

        .message-assistant code {
            padding: 0.05rem 0.32rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 6px;
            font-size: 0.86em;
        }

        /* ====================================================
           CAMPO DO CHAT
           ==================================================== */

        [data-testid="stChatInput"] {
            width: min(820px, 88vw);
            margin-right: auto;
            margin-left: auto;
        }

        [data-testid="stChatInput"] > div {
            background: #17161e;
            border: 1px solid #9b5fc4;
            border-radius: 16px;
            box-shadow:
                0 10px 35px rgba(0, 0, 0, 0.25),
                0 0 0 1px rgba(155, 95, 196, 0.08);
        }

        [data-testid="stChatInput"] textarea {
            color: #f5f3f7 !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: #85818e !important;
        }

        /* ====================================================
           PAGINAS
           ==================================================== */

        .workspace-page {
            width: min(1000px, 88vw);
            margin: 0 auto;
            padding-top: 4.5rem;
            padding-bottom: 5rem;
        }

        .workspace-title {
            margin-bottom: 0.5rem;
            color: #f6f3f8;
            font-size: 2rem;
            font-weight: 700;
            line-height: 1.2;
            letter-spacing: -0.04em;
        }

        .workspace-subtitle {
            margin-bottom: 2rem;
            color: #928e9d;
            font-size: 0.92rem;
            line-height: 1.55;
        }

        .empty-workspace {
            padding: 2rem;
            background: #15141b;
            border: 1px dashed #302d38;
            border-radius: 12px;
            color: #817c8b;
            text-align: center;
        }

        /* ====================================================
           DOCUMENTOS
           ==================================================== */

        .document-summary {
            margin-bottom: 0.8rem;
            padding: 1rem 1.1rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 12px;
        }

        .document-name {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 650;
        }

        .document-type {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.72rem;
        }

        .document-content {
            padding: 1rem;
            background: #111016;
            border: 1px solid #292631;
            border-radius: 10px;
            color: #c9c4cf;
            font-size: 0.82rem;
            line-height: 1.6;
            white-space: pre-wrap;
            overflow-x: auto;
        }

        /* ====================================================
           DADOS
           ==================================================== */

        .data-card {
            margin-bottom: 1rem;
            padding: 1rem;
            background: #17161e;
            border: 1px solid #292631;
            border-radius: 12px;
        }

        .data-card-title {
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 650;
        }

        .data-card-subtitle {
            margin-top: 0.25rem;
            color: #77727f;
            font-size: 0.72rem;
        }

        /* ====================================================
           STATUS
           ==================================================== */

        .status-title {
            margin-bottom: 0.7rem;
            color: #f1eef5;
            font-size: 0.95rem;
            font-weight: 700;
        }

        .status-item {
            margin: 0.55rem 0;
            color: #85808f;
            font-size: 0.75rem;
        }

        </style>
        """
    )
