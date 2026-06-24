# SmartFlowAI-pro

[![CI Pipeline](https://github.com/emielregis2/SmartFlowAI-pro/actions/workflows/ci.yml/badge.svg)](https://github.com/emielregis2/SmartFlowAI-pro/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)

## Czym jest ten projekt?

SmartFlowAI-pro to narzędzie dla menedżerów i właścicieli firm, którzy chcą zautomatyzować
swoje procesy biznesowe, ale nie wiedzą od czego zacząć.

Działanie jest proste: opisujesz słowami co robisz ręcznie (np. *"co poniedziałek rano
przeglądam zamówienia w Excelu, sprawdzam stany magazynowe, wysyłam podsumowanie mailem
do 5 osób"*) — a aplikacja przez GPT-4o analizuje ten proces i zwraca konkretną rekomendację:
jakie narzędzie zastosować, ile czasu zaoszczędzisz, ile to kosztuje i jak wdrożyć krok po kroku.

**Dla kogo:** dyrektorzy, kierownicy, właściciele MŚP, którzy mają powtarzalne procesy
i chcą je usprawnić bez zatrudniania konsultanta za 500 zł/h.

**Problem który rozwiązuje:** większość firm wie, że można "coś zautomatyzować", ale nie wie
co dokładnie, jak to wycenić ani jak zacząć. SmartFlowAI daje konkretną odpowiedź w 30 sekund.

---

## Historia projektu

Projekt powstał w 2 dni jako zaliczenie kursu **10xDevs**, zbudowany w Cursorze z pomocą
Claude Sonnet 4. Następnie przepisany zgodnie ze standardami kursu **Ewolucja Developera** —
jako praktyczny dowód, że tryb pracy z AI zmienił się fundamentalnie: z "wklejania kodu"
na świadome projektowanie architektury z plikami kontekstowymi dla agentów.

| | SmartFlowAI v1 (Cursor, 10xDevs) | SmartFlowAI-pro v2 (Claude, Ewolucja Dev) |
|---|---|---|
| Architektura | 1 plik `streamlit_app.py`, 400+ linii | Warstwy: `services / ui / utils` |
| Instrukcje dla AI | `.cursorrules.txt` — opis kodu | `CLAUDE.md` — zasady, zakazy, decyzje |
| Testy | 10 plików płasko w rootcie | Piramida: `tests/unit/` + `tests/integration/` |
| CI/CD | Podstawowy `ci.yml` | TEST (flake8 + pytest) + SECURITY (Trivy) |
| Sekrety | `.env.new` przypadkowo w repo ⚠️ | `.gitignore` + GitHub Secrets ✅ |

---

## Funkcje aplikacji

- 🔐 **Logowanie** — Supabase Auth (email + hasło)
- ➕ **Dodawanie procesów** — formularz z walidacją
- 🤖 **Analiza AI** — 3 poziomy głębokości przez GPT-4o:
  - *Podstawowa* — 5 szybkich rekomendacji
  - *Pogłębiona* — szczegółowa analiza z szacunkami ROI i planem 6-tygodniowym
  - *Ekspercka* — pełna analiza z mapą ryzyk, KPI i 8-tygodniowym harmonogramem
- 🏢 **Kontekst firmy** — branża, wielkość, budżet na automatyzację
- ✏️ **Edycja procesów** — modyfikuj opis i analizę w dowolnym momencie
- 📄 **Export do PDF** — raport ze wszystkimi procesami i analizami
- 🗑️ **Usuwanie** — pełne CRUD

---

## Quick Start

```bash
git clone https://github.com/emielregis2/SmartFlowAI-pro.git
cd SmartFlowAI-pro
pip install -r requirements.txt
cp .env.example .env
# Uzupełnij .env swoimi kluczami (Supabase + OpenAI)
streamlit run streamlit_app.py
# Otwórz http://localhost:8501
```

**Konta testowe:** `test@smartflowai.com` / `test123`

---

## Konfiguracja bazy danych (Supabase)

Uruchom w Supabase SQL Editor:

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

---

## Uruchamianie testów

```bash
pytest tests/unit/ -v          # testy jednostkowe (szybkie, bez API)
pytest tests/ -v               # wszystkie testy
black src/ tests/              # formatowanie kodu
flake8 src/ tests/             # linting
```

---

## Struktura projektu

```
SmartFlowAI-pro/
├── CLAUDE.md                    # Instrukcje dla agentów AI (Claude Code, Copilot)
├── AGENTS.md                    # Instrukcje dla Codex CLI
├── streamlit_app.py             # Entry point — tylko routing, zero logiki
├── src/
│   ├── services/
│   │   ├── ai_service.py        # Integracja OpenAI GPT-4o
│   │   ├── db_service.py        # Operacje Supabase (CRUD + auth)
│   │   └── pdf_service.py       # Generowanie raportów PDF
│   ├── ui/
│   │   ├── login_view.py        # Widok logowania
│   │   └── dashboard_view.py    # Główny dashboard
│   └── utils/
│       └── validators.py        # Walidatory (czyste funkcje, łatwe do testowania)
├── tests/
│   ├── unit/                    # Testy bez zależności zewnętrznych
│   └── integration/             # Testy z mockami Supabase i OpenAI
├── docs/
│   ├── architecture.md          # Diagram warstw i uzasadnienie decyzji
│   └── screenshots/             # Zrzuty ekranu działającej aplikacji
└── .github/workflows/
    └── ci.yml                   # Pipeline CI: TEST + SECURITY (Trivy)
```

---

## Stack technologiczny

| Warstwa | Technologia | Dlaczego |
|---|---|---|
| Frontend | Streamlit | Zero JS, deploy na Streamlit Cloud za darmo |
| Backend | Python 3.11 | Najlepszy ekosystem AI/ML |
| Baza danych | Supabase (PostgreSQL) | Gotowe auth + Row Level Security bez pisania backendu |
| AI | OpenAI GPT-4o | Najlepsza jakość analizy procesów biznesowych |
| PDF | fpdf2 | Prosta obsługa polskich znaków |
| CI/CD | GitHub Actions | Darmowe dla publicznych repozytoriów |
| Skanowanie bezpieczeństwa | Trivy | SCA + sekrety w jednym narzędziu |

---

## Autor

**Dariusz Gąsior** — Dyrektor IT

- 📁 Projekt v1: [SmartFlowAI](https://github.com/emielregis2/SmartFlowAI) — kurs 10xDevs, Cursor + Claude
- 📁 Projekt v2: [SmartFlowAI-pro](https://github.com/emielregis2/SmartFlowAI-pro) — kurs Ewolucja Developera, przepisany ze standardami AI-driven development
- 🐙 GitHub: [github.com/emielregis2](https://github.com/emielregis2)
