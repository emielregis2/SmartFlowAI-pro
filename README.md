# SmartFlowAI-pro

[![CI Pipeline](https://github.com/emielregis2/SmartFlowAI-pro/actions/workflows/ci.yml/badge.svg)](https://github.com/emielregis2/SmartFlowAI-pro/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)

Aplikacja do analizy procesow biznesowych przez AI (GPT-4o).
Przepisana wersja projektu zaliczeniowego kursu **Ewolucja Developera** (10xDevs).

> **Porownanie wersji:**
> | | SmartFlowAI (v1, Cursor) | SmartFlowAI-pro (v2, Claude) |
> |---|---|---|
> | Architektura | 1 plik, 400+ linii | Warstwy: services / ui / utils |
> | Context file | `.cursorrules.txt` (opis) | `CLAUDE.md` (zasady + zakazy) |
> | Testy | 10 plikow w rootcie | Piramida: unit + integration |
> | CI/CD | ci.yml (podstawowy) | TEST + SECURITY (bramki binarne) |
> | Secrets | `.env.new` w repo | `.gitignore` + GitHub Secrets |

## Quick Start

```bash
git clone https://github.com/emielregis2/SmartFlowAI-pro.git
cd SmartFlowAI-pro
pip install -r requirements.txt
cp .env.example .env
# Uzupelnij .env swoimi kluczami
streamlit run streamlit_app.py
```

## Konfiguracja bazy (Supabase SQL Editor)

```sql
CREATE TABLE processes (
    id BIGSERIAL PRIMARY KEY,
    user_email TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    ai_analysis TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
ALTER TABLE processes ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users manage own" ON processes
FOR ALL USING (auth.email() = user_email);
```

## Testowanie

```bash
pytest tests/unit/ -v
pytest tests/ -v
black src/ tests/
flake8 src/ tests/
```

## Funkcje

- Logowanie przez Supabase Auth
- Dodawanie i edycja procesow biznesowych
- Analiza AI - 3 poziomy glebokosci (GPT-4o)
- Kontekst firmy (branza, wielkosc, budzet)
- Export do PDF
- CI/CD: automatyczne testy i skan bezpieczenstwa

## Struktura projektu

```
SmartFlowAI-pro/
├── CLAUDE.md                    # Context file dla agentow AI
├── AGENTS.md                    # Instrukcje dla Codex CLI / Copilot
├── streamlit_app.py             # Entry point (tylko routing)
├── src/
│   ├── services/
│   │   ├── ai_service.py        # Integracja OpenAI GPT-4o
│   │   ├── db_service.py        # Operacje Supabase
│   │   └── pdf_service.py       # Generowanie PDF
│   ├── ui/
│   │   ├── login_view.py        # Widok logowania
│   │   └── dashboard_view.py    # Glowny dashboard
│   └── utils/
│       └── validators.py        # Walidatory (czyste funkcje)
├── tests/
│   ├── unit/                    # Testy bez zewnetrznych zaleznosci
│   └── integration/             # Testy z mockami API
├── docs/
│   └── architecture.md          # Dokumentacja architektury
└── .github/workflows/
    └── ci.yml                   # Pipeline: TEST + SECURITY
```

## Autor

**Dariusz Gasior** - Dyrektor IT
Projekt v1: [SmartFlowAI](https://github.com/emielregis2/SmartFlowAI) (kurs 10xDevs, Cursor)
Projekt v2: SmartFlowAI-pro (kurs Ewolucja Developera, przepisany ze standardami kursu)
