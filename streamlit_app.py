"""
SmartFlowAI-pro - Entry Point

Ten plik zawiera WYLACZNIE routing miedzy widokami Streamlit.
Cala logika biznesowa jest w src/services/.
Caly UI jest w src/ui/.

Zasada: jesli cos tu nie pasuje do if/elif/st.session_state - przeniesc do src/
"""
import logging
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

from src.ui.login_view import render_login
from src.ui.dashboard_view import render_dashboard

st.set_page_config(
    page_title="SmartFlowAI-pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "user_email" not in st.session_state:
    st.session_state.user_email = None
if "current_view" not in st.session_state:
    st.session_state.current_view = "login"


def main() -> None:
    """Glowna funkcja routingu - decyduje ktory widok pokazac."""
    if st.session_state.user_email is None:
        render_login()
    else:
        render_dashboard()


main()
