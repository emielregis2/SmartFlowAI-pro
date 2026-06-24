"""
Walidatory - czyste funkcje walidujace dane wejsciowe.
Latwe do testowania jednostkowego (zero zaleznosci zewnetrznych).
"""
from __future__ import annotations


def validate_email(email: str) -> tuple[bool, str]:
    """Waliduje format adresu email."""
    if not email or not email.strip():
        return False, "Email nie moze byc pusty."
    if "@" not in email:
        return False, "Email musi zawierac znak @."
    parts = email.split("@")
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return False, "Niepoprawny format emaila."
    if "." not in parts[1]:
        return False, "Niepoprawna domena emaila."
    return True, ""


def validate_process_title(title: str) -> tuple[bool, str]:
    """Waliduje nazwe procesu."""
    if not title or not title.strip():
        return False, "Nazwa procesu nie moze byc pusta."
    if len(title.strip()) < 3:
        return False, "Nazwa procesu musi miec co najmniej 3 znaki."
    if len(title) > 200:
        return False, "Nazwa procesu nie moze przekraczac 200 znakow."
    return True, ""


def validate_process_description(description: str) -> tuple[bool, str]:
    """Waliduje opis procesu przed analiza AI."""
    if not description or not description.strip():
        return False, "Opis procesu nie moze byc pusty."
    if len(description.strip()) < 20:
        return False, "Opis procesu musi miec co najmniej 20 znakow (opisz dokladniej)."
    if len(description) > 5000:
        return False, "Opis procesu nie moze przekraczac 5000 znakow."
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Waliduje haslo uzytkownika."""
    if not password:
        return False, "Haslo nie moze byc puste."
    if len(password) < 6:
        return False, "Haslo musi miec co najmniej 6 znakow."
    return True, ""
