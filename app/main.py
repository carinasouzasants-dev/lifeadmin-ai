import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ui.sidebar import render_sidebar
from src.ui.state import initialize_session_state
from src.ui.styles import inject_styles
from src.ui.workspaces import render_active_workspace

st.set_page_config(
    page_title="LifeAdmin AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_session_state()
inject_styles()
render_sidebar()
render_active_workspace()
