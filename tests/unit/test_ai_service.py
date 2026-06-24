"""
Testy jednostkowe serwisu AI.
Mockujemy OpenAI - nie placimy za testy!
"""
import pytest
from unittest.mock import MagicMock, patch
from src.services.ai_service import (
    AnalysisDepth, AnalysisResult, CompanyContext,
    analyze_process, _build_system_prompt, _build_user_prompt,
)


class TestBuildSystemPrompt:
    def test_basic_depth_contains_5_punktow(self):
        prompt = _build_system_prompt(AnalysisDepth.BASIC, None)
        assert "5" in prompt

    def test_expert_depth_contains_kpi(self):
        prompt = _build_system_prompt(AnalysisDepth.EXPERT, None)
        assert "KPI" in prompt

    def test_context_included_when_provided(self):
        context = CompanyContext(size="11-50 osob", industry="IT", budget="2000 zl")
        prompt = _build_system_prompt(AnalysisDepth.BASIC, context)
        assert "11-50 osob" in prompt
        assert "IT" in prompt

    def test_no_context_no_firma_section(self):
        prompt = _build_system_prompt(AnalysisDepth.BASIC, None)
        assert "Kontekst firmy" not in prompt


class TestBuildUserPrompt:
    def test_contains_title(self):
        prompt = _build_user_prompt("Fakturowanie", "Opis procesu...")
        assert "Fakturowanie" in prompt

    def test_contains_description(self):
        prompt = _build_user_prompt("Tytul", "Moj opis procesu")
        assert "Moj opis procesu" in prompt


class TestAnalyzeProcess:
    def test_returns_error_when_no_api_key(self):
        import os
        original = os.environ.pop("OPENAI_API_KEY", None)
        try:
            result = analyze_process("Fakturowanie", "Opis procesu do analizy")
            assert result.success is False
            assert "OPENAI_API_KEY" in result.error_message
        finally:
            if original:
                os.environ["OPENAI_API_KEY"] = original

    @patch("src.services.ai_service.OpenAI")
    def test_returns_success_on_valid_response(self, mock_openai_class):
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        mock_usage = MagicMock()
        mock_usage.total_tokens = 150
        mock_choice = MagicMock()
        mock_choice.message.content = "Rekomendacja: uzyj Zapier + iFirma"
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        mock_response.usage = mock_usage
        mock_client.chat.completions.create.return_value = mock_response
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key-123"}):
            result = analyze_process("Fakturowanie", "Reczne wystawianie faktur w Excelu co miesiac")
        assert result.success is True
        assert "Zapier" in result.content
        assert result.tokens_used == 150

    @patch("src.services.ai_service.OpenAI")
    def test_returns_error_on_api_exception(self, mock_openai_class):
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("Rate limit exceeded")
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            result = analyze_process("Test", "Opis procesu testowego do analizy AI")
        assert result.success is False
        assert "Rate limit" in result.error_message


class TestAnalysisDepth:
    def test_display_names_returns_all_depths(self):
        names = AnalysisDepth.display_names()
        assert len(names) == 3
        assert AnalysisDepth.BASIC in names.values()
        assert AnalysisDepth.DETAILED in names.values()
        assert AnalysisDepth.EXPERT in names.values()
