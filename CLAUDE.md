# SmartFlowAI-pro — CLAUDE.md

> Ten plik jest instrukcją dla agentów AI (Claude Code, GitHub Copilot, Codex CLI).
> Czytaj go zanim zaczniesz cokolwiek edytować w tym projekcie.

---

## Co to jest ten projekt i po co istnieje

SmartFlowAI-pro to aplikacja webowa, która pomaga menedżerom i właścicielom firm
zidentyfikować i zautomatyzować powtarzalne procesy biznesowe. Użytkownik opisuje
słowami co robi ręcznie — AI (GPT-4o) analizuje i zwraca konkretną rekomendację
z narzędziem, szacunkiem ROI i planem wdrożenia.

Projekt jest **przepisaną wersją** oryginalnego SmartFlowAI (github.com/emielregis2/SmartFlowAI),
który był monoplikiem 400+ linii. Celem przepisania było zastosowanie standardów
z kursu "Ewolucja Developera" — separacja warstw, context files dla agentów, CI/CD z bramkami.

**Kontekst biznesowy:** autor to Dyrektor IT (nie developer), który kursem udowodnił
sobie i organizacji, że może samodzielnie budować działające aplikacje z AI.

---

## Stack technologiczny

- **Python 3.11** — język projektu
- **Streamlit** — UI (renderuje się w przeglądarce, deployment na Streamlit Cloud)
- **Supabase** — baza danych PostgreSQL + auth (email/hasło) + Row Level Security
- **OpenAI GPT-4o** — silnik analizy procesów
- **fpdf2** — generowanie PDF z wynikami analizy
- **pytest + black + flake8** — testy i linting
- **GitHub Actions** — CI/CD (pipeline TEST + SECURITY)

---

## Architektura — warstwy i odpowiedzialności

Najważniejsza zasada: **każda warstwa ma jedną odpowiedzialność i nie miesza się z innymi.**

```
streamlit_app.py          ← TYLKO routing (if zalogowany → dashboard, else → login)
        │
        ├── src/ui/               ← renderowanie widoków Streamlit
        │     ├── login_view.py   ← formularz logowania, wywołuje db_service.login()
        │     └── dashboard_view.py ← listy, formularze, przyciski
        │
        ├── src/services/         ← cała logika biznesowa (ZERO kodu Streamlit tutaj)
        │     ├── ai_service.py   ← buduje prompty, wywołuje OpenAI, zwraca AnalysisResult
        │     ├── db_service.py   ← CRUD procesów + auth przez Supabase, zwraca dataclasses
        │     └── pdf_service.py  ← generuje PDF z listy Process, zwraca bytes
        │
        └── src/utils/            ← czyste funkcje pomocnicze (zero side-effects)
              └── validators.py   ← walidacja emaila, tytułu, opisu, hasła
```

**Przepływ danych:**
`Użytkownik klika → UI wywołuje service → service zwraca dataclass → UI renderuje`

UI nie zna implementacji serwisu. Serwis nie wie że istnieje Streamlit.

---

## Komendy — workflow

```bash
# Uruchomienie aplikacji lokalnie
streamlit run streamlit_app.py

# Testy (uruchamiaj przed każdym commitem)
pytest tests/unit/ -v              # szybkie, bez zewnętrznych zależności
pytest tests/integration/ -v       # z mockami Supabase i OpenAI
pytest tests/ -v                   # wszystkie

# Jakość kodu
black src/ tests/ streamlit_app.py       # formatowanie
flake8 src/ tests/ --max-line-length=100 # linting

# Instalacja zależności
pip install -r requirements.txt          # produkcja
pip install -r requirements-dev.txt      # dev + testy
```

---

## Constraints — czego NIGDY nie robić

Te zakazy wynikają z błędów popełnionych w v1 projektu. Każdy kosztował debugowanie.

**1. NIGDY nie pisz logiki biznesowej w `streamlit_app.py`**
Plik ma zawierać wyłącznie `if/elif` i wywołania funkcji z `src/`.
Jeśli piszesz `client.table(...)` albo `OpenAI(...)` w streamlit_app.py — przenieś to do `src/services/`.

**2. NIGDY nie commituj `.env`**
Plik `.env` jest w `.gitignore`. Sekrety na lokalnym środowisku: plik `.env` (skopiowany z `.env.example`).
Sekrety na produkcji (Streamlit Cloud): panel Secrets projektu.
Na GitHub: GitHub Secrets w ustawieniach repo.

**3. NIGDY nie wyłączaj RLS w Supabase w kodzie produkcyjnym**
Skrypty `disable_rls_*.sql` istniały w v1 i są w `.gitignore`. Nie twórz nowych.
RLS (Row Level Security) musi być ZAWSZE włączone — bez tego każdy użytkownik widzi procesy innych.

**4. NIGDY nie ładuj zmiennych środowiskowych ręcznie**
Używaj wyłącznie `os.environ.get("KLUCZ")`. Nie używaj `dotenv.load_dotenv()` w serwisach —
tylko w `streamlit_app.py` na samej górze (i tylko lokalnie).

**5. NIGDY nie merguj PR z czerwonym statusem CI**
Pipeline `ci.yml` ma dwie bramki: TEST i SECURITY. Obie muszą być zielone.

**6. NIGDY nie instaluj nowych bibliotek bez aktualizacji `requirements.txt`**
Jeśli dodajesz `import requests` — dopisz `requests>=2.31.0` do `requirements.txt`.

---

## Struktura testów

Zasada: testy jednostkowe nie dotykają internetu ani bazy danych.

```
tests/
├── unit/
│   ├── test_validators.py      # czyste funkcje, zero mocków
│   ├── test_ai_service.py      # mock OpenAI przez unittest.mock
│   └── test_pdf_service.py     # generowanie PDF lokalnie (fpdf2)
└── integration/
    └── (przyszłe testy z mockiem Supabase)
```

Każda nowa funkcja w `src/` powinna mieć co najmniej jeden test w `tests/unit/`.

---

## Zmienne środowiskowe

| Zmienna | Opis | Gdzie wziąć |
|---|---|---|
| `SUPABASE_URL` | URL projektu Supabase | dashboard.supabase.com → projekt → Settings → API |
| `SUPABASE_ANON_KEY` | Klucz publiczny Supabase | dashboard.supabase.com → projekt → Settings → API |
| `OPENAI_API_KEY` | Klucz API OpenAI | platform.openai.com/api-keys |

---

## Decyzje architektoniczne i ich uzasadnienie

Dokumentuję tu decyzje, których agent nie odgadnie z kodu:

**Streamlit zamiast FastAPI + React**
MVP potrzebował działać w 2 dni. Streamlit Cloud = deploy za darmo bez Dockera.
Jeśli projekt urośnie i będzie potrzebował SPA — dopiero wtedy migracja do FastAPI.

**Supabase zamiast lokalnej PostgreSQL**
Gotowe auth (email/hasło, magic link, OAuth) bez pisania własnego backendu.
Row Level Security na poziomie bazy — użytkownicy nie mogą odczytać cudzych danych
nawet jeśli ktoś przejdzie przez frontend.

**fpdf2 zamiast ReportLab**
fpdf2 ma prostsze API dla prostych raportów. ReportLab jest potężniejszy, ale overkill.
Uwaga: Helvetica (wbudowany font) nie obsługuje polskich znaków — konwersja w `_safe_text()`.

**Dataclasses zamiast surowych dict**
`Process`, `AuthResult`, `AnalysisResult` jako dataclasses = type hints + autocomplete + łatwiejsze testy.
Nie używaj `{"id": 1, "title": "..."}` — używaj `Process(id=1, title="...")`.

**GPT-4o zamiast GPT-3.5**
Jakość analizy procesów biznesowych jest znacząco lepsza. Koszt jest wyższy,
ale dla tego zastosowania (analiza na żądanie, nie masowe) jest akceptowalny.

---

## Gotchas — znane pułapki

- **Streamlit rerenderuje cały widok** przy każdej interakcji użytkownika.
  Stan między renderowaniami trzymaj w `st.session_state`, nie w zmiennych lokalnych.

- **Supabase anon key jest publiczny** — to normalne, to klucz do API, nie sekret.
  Bezpieczeństwo zapewnia RLS na poziomie bazy, nie ukrywanie klucza.

- **fpdf2 deprecation warning** — parametr `ln=True` jest przestarzały.
  Używaj `new_x=XPos.LMARGIN, new_y=YPos.NEXT` (już poprawione w pdf_service.py).

- **Supabase auth.sign_in_with_password** zwraca obiekt, nie rzuca wyjątku przy złym haśle.
  Sprawdzaj `response.user` a nie `try/except`.
