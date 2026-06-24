"""
Serwis AI - integracja z OpenAI GPT-4o.
Odpowiada wylacznie za: budowanie promptow, wywolania API, zwracanie wynikow.
NIE zawiera zadnego kodu Streamlit.
"""
from __future__ import annotations
import logging
import os
from dataclasses import dataclass
from enum import Enum
from typing import Optional
from openai import OpenAI

logger = logging.getLogger(__name__)


class AnalysisDepth(str, Enum):
    """Poziomy glebokosci analizy AI."""
    BASIC = "basic"
    DETAILED = "detailed"
    EXPERT = "expert"

    @classmethod
    def display_names(cls) -> dict[str, "AnalysisDepth"]:
        return {
            "Podstawowa (szybka)": cls.BASIC,
            "Poglebiena (z wyszukiwaniem)": cls.DETAILED,
            "Ekspercka (pelna analiza)": cls.EXPERT,
        }


@dataclass
class CompanyContext:
    """Kontekst firmy dla spersonalizowanej analizy."""
    size: str
    industry: str
    budget: str


@dataclass
class AnalysisResult:
    """Wynik analizy procesu przez AI."""
    content: str
    depth: AnalysisDepth
    tokens_used: int
    success: bool
    error_message: Optional[str] = None


def _build_system_prompt(depth: AnalysisDepth, context: Optional[CompanyContext]) -> str:
    """Buduje system prompt dostosowany do poziomu analizy."""
    base = (
        "Jestes ekspertem ds. automatyzacji procesow biznesowych z 15-letnim doswiadczeniem. "
        "Analizujesz procesy i rekomenduj konkretne narzedzia z szacunkami ROI."
    )
    if context:
        base += (
            f"\n\nKontekst firmy:"
            f"\n- Wielkosc: {context.size}"
            f"\n- Branza: {context.industry}"
            f"\n- Budzet na automatyzacje: {context.budget}"
        )
    depth_instructions = {
        AnalysisDepth.BASIC: "\n\nFormat: 5 konkretnych punktow z rekomendacjami. Krotko i na temat.",
        AnalysisDepth.DETAILED: (
            "\n\nFormat: szczegolowa analiza z:\n"
            "1. Dekompozycja krokow procesu\n2. Rekomendowane narzedzie glowne\n"
            "3. Szacowane oszczednosci czasowe\n4. Szacowany ROI\n5. Plan wdrozenia (6 tygodni)"
        ),
        AnalysisDepth.EXPERT: (
            "\n\nFormat: pelna analiza ekspercka z:\n"
            "1. Dekompozycja krokow z czasami\n2. Mapa ryzyk automatyzacji\n"
            "3. Rekomendowane rozwiazanie z alternatywami\n4. Szczegolowe oszczednosci\n"
            "5. 8-tygodniowy plan wdrozenia\n6. KPI do mierzenia sukcesu\n"
            "7. Potencjalne pulapki i jak ich uniknac"
        ),
    }
    return base + depth_instructions[depth]


def _build_user_prompt(title: str, description: str) -> str:
    """Buduje prompt uzytkownika z danych procesu."""
    return (
        f"Przeanalizuj nastepujacy proces biznesowy:\n\n"
        f"**Nazwa procesu:** {title}\n\n"
        f"**Opis:**\n{description}\n\n"
        f"Podaj konkretne rekomendacje automatyzacji."
    )


def analyze_process(
    title: str,
    description: str,
    depth: AnalysisDepth = AnalysisDepth.BASIC,
    context: Optional[CompanyContext] = None,
) -> AnalysisResult:
    """
    Analizuje proces biznesowy przez OpenAI GPT-4o.

    Args:
        title: Nazwa procesu
        description: Opis procesu do analizy
        depth: Poziom glebokosci analizy
        context: Opcjonalny kontekst firmy

    Returns:
        AnalysisResult z trescia analizy lub informacja o bledzie
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return AnalysisResult(
            content="", depth=depth, tokens_used=0, success=False,
            error_message="Brak klucza OPENAI_API_KEY w zmiennych srodowiskowych.",
        )
    client = OpenAI(api_key=api_key)
    model_config = {
        AnalysisDepth.BASIC: {"model": "gpt-4o", "max_tokens": 800},
        AnalysisDepth.DETAILED: {"model": "gpt-4o", "max_tokens": 1500},
        AnalysisDepth.EXPERT: {"model": "gpt-4o", "max_tokens": 2500},
    }
    config = model_config[depth]
    try:
        response = client.chat.completions.create(
            model=config["model"],
            max_tokens=config["max_tokens"],
            messages=[
                {"role": "system", "content": _build_system_prompt(depth, context)},
                {"role": "user", "content": _build_user_prompt(title, description)},
            ],
        )
        content = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else 0
        logger.info("Analiza zakonczona. Tokeny: %d, Glebokosc: %s", tokens, depth.value)
        return AnalysisResult(content=content, depth=depth, tokens_used=tokens, success=True)
    except Exception as e:
        logger.error("Blad OpenAI API: %s", str(e))
        return AnalysisResult(
            content="", depth=depth, tokens_used=0, success=False,
            error_message=f"Blad API: {str(e)}",
        )
