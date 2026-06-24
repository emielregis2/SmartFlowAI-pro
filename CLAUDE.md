# SmartFlowAI-pro - Context File dla agentow AI

## Cel projektu
Aplikacja do analizy procesow biznesowych przez AI (OpenAI GPT-4o).
Uzytkownik opisuje proces -> AI zwraca rekomendacje automatyzacji z ROI i planem wdrozenia.
Stack: Python 3.11, Streamlit, Supabase (auth + baza), OpenAI API, fpdf2.

## Architektura - warstwy i odpowiedzialnosci
- `streamlit_app.py` - entry point, tylko routing widokow, zero logiki biznesowej
- `src/services/ai_service.py` - integracja z OpenAI, budowanie promptow, poziomy analizy
- `src/services/db_service.py` - wszystkie operacje na Supabase (CRUD procesow, auth)
- `src/services/pdf_service.py` - generowanie PDF z wynikami analizy
- `src/ui/` - komponenty Streamlit: login_view, dashboard_view
- `src/utils/` - helpery: validators.py
- `tests/unit/` - testy czystych funkcji
- `tests/integration/` - testy z mockiem Supabase i OpenAI

## Code Style
- Python 3.11+, type hints WSZEDZIE: `def func(param: str) -> dict:`
- Docstringi na kazdej publicznej funkcji (format Google)
- Komentarze po polsku dla logiki biznesowej
- Maksymalnie 80 linii na funkcje
- Uzywaj `dataclasses` do struktur danych, nie surowych dict

## Workflow (komendy)
```
streamlit run streamlit_app.py
pytest tests/ -v
black src/ tests/ streamlit_app.py
flake8 src/ tests/ --max-line-length=100
```

## Constraints - czego NIE robic
- NIGDY nie pisz logiki biznesowej w `streamlit_app.py`
- NIGDY nie laduj `.env` recznie - tylko przez `os.environ.get()`
- NIGDY nie commituj `.env` - jest w `.gitignore`
- NIGDY nie wylaczaj RLS w Supabase na produkcji
- NIGDY nie merguj PR z czerwonym statusem CI

## Decyzje architektoniczne
- Streamlit zamiast FastAPI+React: MVP, Streamlit Cloud deploy za darmo
- Supabase zamiast lokalnej PostgreSQL: gotowe auth + Row Level Security
- fpdf2 zamiast ReportLab: prostsza obsluga UTF-8
- GPT-4o: jakosc rekomendacji uzasadnia wyzszy koszt
