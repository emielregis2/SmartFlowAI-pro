# SmartFlowAI-pro - Agent Instructions

## Stack
Python 3.11, Streamlit, Supabase, OpenAI GPT-4o, fpdf2, pytest

## Commands
- Run app: `streamlit run streamlit_app.py`
- Run tests: `pytest tests/ -v`
- Lint: `black src/ tests/ && flake8 src/ tests/ --max-line-length=100`
- Install: `pip install -r requirements.txt`
- Install dev: `pip install -r requirements-dev.txt`

## Project Layout
- `streamlit_app.py` - entry point only, no business logic
- `src/services/` - ai_service, db_service, pdf_service
- `src/ui/` - Streamlit view components
- `src/utils/` - validators, formatters, helpers
- `tests/unit/` - pure function tests
- `tests/integration/` - mocked external services

## Hard Rules
1. All business logic in `src/` - never in `streamlit_app.py`
2. Never commit `.env` or real API keys
3. Never disable Supabase RLS in production code
4. Type hints on every function
5. Every new feature needs at least one unit test
