"""
Serwis PDF - generowanie raportow z procesow i analiz AI.
Uzywa fpdf2. NIE zawiera zadnego kodu Streamlit.
"""
from __future__ import annotations
import logging
from datetime import datetime
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.services.db_service import Process

logger = logging.getLogger(__name__)


def generate_report(processes: list["Process"]) -> bytes:
    """
    Generuje PDF z lista procesow i ich analizami AI.

    Args:
        processes: Lista procesow do raportu

    Returns:
        Bajty pliku PDF gotowe do pobrania przez Streamlit
    """
    from fpdf import FPDF, XPos, YPos

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(31, 119, 180)
    pdf.cell(0, 12, "SmartFlowAI-pro - Raport Procesow",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(
        0, 6,
        f"Wygenerowano: {datetime.now().strftime('%d.%m.%Y %H:%M')} | Procesow: {len(processes)}",
        new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C",
    )
    pdf.ln(8)

    for i, process in enumerate(processes, 1):
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(31, 119, 180)
        pdf.cell(0, 8, _safe_text(f"{i}. {process.title}"),
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(0, 6, "Opis procesu:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(80, 80, 80)
        pdf.multi_cell(0, 5, _safe_text(process.description))
        pdf.ln(3)

        if process.ai_analysis:
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(60, 60, 60)
            pdf.cell(0, 6, "Analiza AI:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(40, 40, 40)
            analysis_text = process.ai_analysis[:2000]
            if len(process.ai_analysis) > 2000:
                analysis_text += "\n[...analiza skrocona w raporcie PDF]"
            pdf.multi_cell(0, 4.5, _safe_text(analysis_text))

        pdf.set_draw_color(200, 200, 200)
        pdf.ln(4)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(6)

    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, "Wygenerowano przez SmartFlowAI-pro | github.com/emielregis2",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    return bytes(pdf.output())


def _safe_text(text: str) -> str:
    """Konwertuje polskie znaki na bezpieczne dla Helvetica (brak UTF-8)."""
    replacements = {
        "a": "a", "c": "c", "e": "e", "l": "l", "n": "n",
        "o": "o", "s": "s", "z": "z", "z": "z",
        "A": "A", "C": "C", "E": "E", "L": "L", "N": "N",
        "O": "O", "S": "S", "Z": "Z", "Z": "Z",
    }
    pl_chars = {"a": "a", "c": "c", "e": "e", "l": "l", "n": "n",
                "o": "o", "s": "s", "x": "z", "z": "z",
                "A": "A", "C": "C", "E": "E", "L": "L", "N": "N",
                "O": "O", "S": "S", "X": "Z", "Z": "Z"}
    result = ""
    for char in text:
        if ord(char) > 127:
            result += char.encode("ascii", "ignore").decode("ascii") or "?"
        else:
            result += char
    return result
