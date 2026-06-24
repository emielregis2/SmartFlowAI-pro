"""Widok logowania - renderuje formularz i obsluguje logowanie przez Supabase."""
from __future__ import annotations
import streamlit as st
from src.services.db_service import login
from src.utils.validators import validate_email, validate_password


def render_login() -> None:
    """Renderuje widok logowania."""
    st.title("SmartFlowAI-pro")
    st.subheader("Analiza procesow biznesowych z AI")
    st.divider()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### Zaloguj sie")
        email = st.text_input("Email", placeholder="twoj@email.pl", key="login_email")
        password = st.text_input("Haslo", type="password", key="login_password")

        if st.button("Zaloguj sie", type="primary", use_container_width=True):
            _handle_login(email, password)

        st.divider()
        st.caption("Konta testowe: `test@smartflowai.com` / `test123`")


def _handle_login(email: str, password: str) -> None:
    """Waliduje dane i wywoluje serwis logowania."""
    email_ok, email_err = validate_email(email)
    if not email_ok:
        st.error(f"❌ {email_err}")
        return
    pass_ok, pass_err = validate_password(password)
    if not pass_ok:
        st.error(f"❌ {pass_err}")
        return
    with st.spinner("Logowanie..."):
        result = login(email, password)
    if result.success:
        st.session_state.user_email = result.user_email
        st.success("✅ Zalogowano!")
        st.rerun()
    else:
        st.error(f"❌ {result.error_message}")
