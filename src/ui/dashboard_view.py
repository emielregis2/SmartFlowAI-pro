"""Widok dashboardu - glowny ekran po zalogowaniu."""
from __future__ import annotations
import streamlit as st
from src.services.ai_service import AnalysisDepth, CompanyContext, analyze_process
from src.services.db_service import (
    create_process, delete_process, get_processes, logout, update_process,
)
from src.services.pdf_service import generate_report
from src.utils.validators import validate_process_description, validate_process_title


def render_dashboard() -> None:
    """Renderuje glowny dashboard aplikacji."""
    _render_sidebar()
    tab1, tab2 = st.tabs(["Moje procesy", "Dodaj nowy proces"])
    with tab1:
        _render_process_list()
    with tab2:
        _render_add_process_form()


def _render_sidebar() -> None:
    """Renderuje boczny pasek z informacjami i akcjami."""
    with st.sidebar:
        st.markdown("### SmartFlowAI-pro")
        st.caption(f"Zalogowany: `{st.session_state.user_email}`")
        st.divider()
        processes = get_processes(st.session_state.user_email)
        st.metric("Twoje procesy", len(processes))
        analyzed = sum(1 for p in processes if p.ai_analysis)
        st.metric("Przeanalizowane", analyzed)
        st.divider()
        if processes:
            pdf_bytes = generate_report(processes)
            st.download_button(
                label="Pobierz PDF",
                data=pdf_bytes,
                file_name="SmartFlowAI_raport.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        if st.button("Wyloguj sie", use_container_width=True):
            logout()
            st.session_state.user_email = None
            st.rerun()


def _render_process_list() -> None:
    """Renderuje liste procesow uzytkownika."""
    processes = get_processes(st.session_state.user_email)
    if not processes:
        st.info("Nie masz jeszcze zadnych procesow. Dodaj pierwszy w zakladce 'Dodaj nowy proces'.")
        return
    st.subheader(f"Twoje procesy ({len(processes)})")
    for process in processes:
        with st.expander(f"📌 {process.title}", expanded=False):
            st.markdown(f"**Opis:** {process.description}")
            if process.ai_analysis:
                st.markdown("---")
                st.markdown("**Analiza AI:**")
                st.markdown(process.ai_analysis)
            else:
                st.caption("_Brak analizy AI_")
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Edytuj", key=f"edit_{process.id}"):
                    st.session_state[f"editing_{process.id}"] = True
            with col2:
                if st.button("Analizuj AI", key=f"analyze_{process.id}", type="primary"):
                    _run_analysis(process)
            with col3:
                if st.button("Usun", key=f"delete_{process.id}"):
                    if delete_process(process.id):
                        st.success("Usunieto proces.")
                        st.rerun()
                    else:
                        st.error("Blad usuwania.")
            if st.session_state.get(f"editing_{process.id}"):
                _render_edit_form(process)


def _render_add_process_form() -> None:
    """Renderuje formularz dodawania nowego procesu."""
    st.subheader("Dodaj nowy proces")
    title = st.text_input("Nazwa procesu", placeholder="np. Wystawianie faktur")
    description = st.text_area(
        "Opis procesu", placeholder="Opisz dokladnie co robisz krok po kroku...", height=150,
    )
    if st.button("Zapisz proces", type="primary"):
        title_ok, title_err = validate_process_title(title)
        if not title_ok:
            st.error(f"❌ {title_err}")
            return
        desc_ok, desc_err = validate_process_description(description)
        if not desc_ok:
            st.error(f"❌ {desc_err}")
            return
        with st.spinner("Zapisywanie..."):
            result = create_process(st.session_state.user_email, title, description)
        if result:
            st.success(f"✅ Proces '{title}' zostal dodany!")
            st.rerun()
        else:
            st.error("❌ Blad zapisu. Sprawdz polaczenie z baza.")


def _render_edit_form(process) -> None:
    """Renderuje formularz edycji istniejacego procesu."""
    st.markdown("---")
    new_title = st.text_input("Nazwa", value=process.title, key=f"title_{process.id}")
    new_desc = st.text_area("Opis", value=process.description, key=f"desc_{process.id}")
    new_analysis = st.text_area(
        "Analiza AI (opcjonalnie edytuj)", value=process.ai_analysis or "",
        key=f"analysis_{process.id}", height=200,
    )
    col_save, col_cancel = st.columns(2)
    with col_save:
        if st.button("Zapisz zmiany", key=f"save_{process.id}", type="primary"):
            if update_process(process.id, new_title, new_desc, new_analysis or None):
                st.success("✅ Zapisano!")
                st.session_state[f"editing_{process.id}"] = False
                st.rerun()
            else:
                st.error("❌ Blad zapisu.")
    with col_cancel:
        if st.button("Anuluj", key=f"cancel_{process.id}"):
            st.session_state[f"editing_{process.id}"] = False
            st.rerun()


def _run_analysis(process) -> None:
    """Uruchamia analize AI dla procesu i zapisuje wynik."""
    st.markdown("---")
    st.markdown("**Opcje analizy:**")
    depth_names = AnalysisDepth.display_names()
    col1, col2, col3 = st.columns(3)
    with col1:
        depth_label = st.selectbox("Glebokosc", list(depth_names.keys()), key=f"depth_{process.id}")
    with col2:
        company_size = st.selectbox(
            "Wielkosc firmy", ["1-10 osob", "11-50 osob", "51-200 osob", "200+ osob"],
            key=f"size_{process.id}",
        )
    with col3:
        industry = st.selectbox(
            "Branza", ["IT", "E-commerce", "Ksiegowosc", "Marketing", "Logistyka", "Inna"],
            key=f"industry_{process.id}",
        )
    budget = st.selectbox(
        "Budzet na automatyzacje",
        ["do 500 zl/mies", "500-2000 zl/mies", "2000-5000 zl/mies", "5000+ zl/mies"],
        key=f"budget_{process.id}",
    )
    if st.button("Analizuj!", key=f"run_analysis_{process.id}", type="primary"):
        depth = depth_names[depth_label]
        context = CompanyContext(size=company_size, industry=industry, budget=budget)
        with st.spinner("Analizuje przez AI... (moze potrwac 15-30 sekund)"):
            result = analyze_process(
                title=process.title, description=process.description, depth=depth, context=context,
            )
        if result.success:
            update_process(process.id, process.title, process.description, result.content)
            st.success("✅ Analiza zakonczona!")
            st.markdown(result.content)
            st.caption(f"_Tokeny uzyte: {result.tokens_used}_")
            st.rerun()
        else:
            st.error(f"❌ {result.error_message}")
