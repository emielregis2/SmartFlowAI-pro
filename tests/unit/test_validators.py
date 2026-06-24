"""
Testy jednostkowe walidatorow.
Czyste funkcje - zero mockow, zero zaleznosci zewnetrznych.
"""
import pytest
from src.utils.validators import (
    validate_email, validate_password,
    validate_process_description, validate_process_title,
)


class TestValidateEmail:
    def test_valid_email(self):
        ok, err = validate_email("user@example.com")
        assert ok is True
        assert err == ""

    def test_missing_at_sign(self):
        ok, err = validate_email("userexample.com")
        assert ok is False
        assert "@" in err

    def test_empty_email(self):
        ok, err = validate_email("")
        assert ok is False
        assert err != ""

    def test_missing_domain_dot(self):
        ok, err = validate_email("user@nodot")
        assert ok is False

    def test_email_with_spaces(self):
        ok, _ = validate_email("   ")
        assert ok is False


class TestValidateProcessTitle:
    def test_valid_title(self):
        ok, err = validate_process_title("Wystawianie faktur")
        assert ok is True
        assert err == ""

    def test_empty_title(self):
        ok, err = validate_process_title("")
        assert ok is False

    def test_too_short_title(self):
        ok, err = validate_process_title("AB")
        assert ok is False
        assert "3" in err

    def test_too_long_title(self):
        ok, err = validate_process_title("A" * 201)
        assert ok is False
        assert "200" in err

    def test_title_with_only_spaces(self):
        ok, _ = validate_process_title("   ")
        assert ok is False


class TestValidateProcessDescription:
    def test_valid_description(self):
        ok, err = validate_process_description(
            "Recznie wystawiam faktury w Excelu i wysylam je mailem do klientow."
        )
        assert ok is True
        assert err == ""

    def test_empty_description(self):
        ok, _ = validate_process_description("")
        assert ok is False

    def test_too_short_description(self):
        ok, err = validate_process_description("Za krotki")
        assert ok is False
        assert "20" in err

    def test_too_long_description(self):
        ok, err = validate_process_description("A" * 5001)
        assert ok is False
        assert "5000" in err


class TestValidatePassword:
    def test_valid_password(self):
        ok, err = validate_password("tajne123")
        assert ok is True
        assert err == ""

    def test_empty_password(self):
        ok, _ = validate_password("")
        assert ok is False

    def test_too_short_password(self):
        ok, err = validate_password("abc")
        assert ok is False
        assert "6" in err
