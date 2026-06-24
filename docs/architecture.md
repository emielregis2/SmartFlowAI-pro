# Architektura SmartFlowAI-pro

## Dlaczego ta architektura?

Poprzednia wersja (SmartFlowAI) miala 400+ linii w jednym pliku streamlit_app.py.
Logika AI, obsluga bazy, generowanie PDF i UI byly wymieszane.

Problem: agent AI nie wiedzial co edytowac bez ryzyka zepsucia czegos innego.
Rozwiazanie: separacja na warstwy - kazda warstwa ma jedna odpowiedzialnosc.

## Diagram warstw

```
streamlit_app.py          <- entry point, TYLKO routing
        |
        +-- src/ui/       <- komponenty Streamlit (renderowanie)
        |     +-- login_view.py
        |     +-- dashboard_view.py
        |
        +-- src/services/ <- logika biznesowa (bez Streamlit!)
        |     +-- ai_service.py    -> OpenAI GPT-4o
        |     +-- db_service.py    -> Supabase CRUD
        |     +-- pdf_service.py   -> generowanie PDF
        |
        +-- src/utils/    <- helpery (czyste funkcje)
              +-- validators.py
```

## Zasada przeplywu danych

Uzytkownik -> UI (st.button) -> wywoluje service -> zwraca dataclass -> UI renderuje

UI NIGDY nie zna szczegolow implementacji serwisu.
Serwis NIGDY nie wie ze jest UI.

## CI/CD Pipeline

```
git push -> GitHub Actions
    +-- TEST job: flake8 + black + pytest
    +-- SECURITY job (po TEST): Trivy SCA + secrets scan
```

Brak merge z czerwonym statusem.
