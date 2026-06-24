"""
Serwis bazy danych - wszystkie operacje na Supabase.
Odpowiada wylacznie za: CRUD procesow, uwierzytelnianie, mapowanie danych.
NIE zawiera zadnego kodu Streamlit ani logiki AI.
"""
from __future__ import annotations
import logging
import os
from dataclasses import dataclass
from typing import Optional
from supabase import Client, create_client

logger = logging.getLogger(__name__)


@dataclass
class Process:
    """Model procesu biznesowego."""
    id: Optional[int]
    user_email: str
    title: str
    description: str
    ai_analysis: Optional[str] = None
    created_at: Optional[str] = None


@dataclass
class AuthResult:
    """Wynik operacji uwierzytelniania."""
    success: bool
    user_email: Optional[str] = None
    error_message: Optional[str] = None


def _get_client() -> Client:
    """Zwraca klienta Supabase."""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_ANON_KEY")
    if not url or not key:
        raise EnvironmentError("Brak SUPABASE_URL lub SUPABASE_ANON_KEY w srodowisku.")
    return create_client(url, key)


def login(email: str, password: str) -> AuthResult:
    """Loguje uzytkownika przez Supabase Auth."""
    try:
        client = _get_client()
        response = client.auth.sign_in_with_password({"email": email, "password": password})
        user = response.user
        if user and user.email:
            return AuthResult(success=True, user_email=user.email)
        return AuthResult(success=False, error_message="Nieprawidlowe dane logowania.")
    except Exception as e:
        return AuthResult(success=False, error_message=str(e))


def logout() -> bool:
    """Wylogowuje biezacego uzytkownika."""
    try:
        _get_client().auth.sign_out()
        return True
    except Exception:
        return False


def get_processes(user_email: str) -> list[Process]:
    """Pobiera wszystkie procesy danego uzytkownika."""
    try:
        client = _get_client()
        response = (
            client.table("processes")
            .select("*")
            .eq("user_email", user_email)
            .order("created_at", desc=True)
            .execute()
        )
        return [
            Process(
                id=row["id"], user_email=row["user_email"],
                title=row["title"], description=row["description"],
                ai_analysis=row.get("ai_analysis"), created_at=row.get("created_at"),
            )
            for row in (response.data or [])
        ]
    except Exception as e:
        logger.error("Blad pobierania procesow: %s", str(e))
        return []


def create_process(user_email: str, title: str, description: str) -> Optional[Process]:
    """Tworzy nowy proces w bazie."""
    try:
        client = _get_client()
        response = (
            client.table("processes")
            .insert({"user_email": user_email, "title": title, "description": description})
            .execute()
        )
        row = (response.data or [{}])[0]
        return Process(id=row.get("id"), user_email=user_email, title=title, description=description)
    except Exception as e:
        logger.error("Blad tworzenia procesu: %s", str(e))
        return None


def update_process(
    process_id: int, title: str, description: str, ai_analysis: Optional[str] = None,
) -> bool:
    """Aktualizuje istniejacy proces."""
    try:
        client = _get_client()
        payload: dict = {"title": title, "description": description}
        if ai_analysis is not None:
            payload["ai_analysis"] = ai_analysis
        client.table("processes").update(payload).eq("id", process_id).execute()
        return True
    except Exception as e:
        logger.error("Blad aktualizacji procesu %d: %s", process_id, str(e))
        return False


def delete_process(process_id: int) -> bool:
    """Usuwa proces z bazy."""
    try:
        _get_client().table("processes").delete().eq("id", process_id).execute()
        return True
    except Exception as e:
        logger.error("Blad usuwania procesu %d: %s", process_id, str(e))
        return False
