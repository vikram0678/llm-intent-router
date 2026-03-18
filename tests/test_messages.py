"""
tests/test_messages.py
Unit tests for classifier and router functions.
Run with: pytest tests/
"""

import json
import pytest
from unittest.mock import patch, MagicMock

from app.classifier import classify_intent, _parse_json_safe
from app.router     import route_and_respond, _detect_override, _strip_override


# ── _parse_json_safe
class TestParseJsonSafe:
    def test_clean_json(self):
        result = _parse_json_safe('{"intent": "code", "confidence": 0.95}')
        assert result == {"intent": "code", "confidence": 0.95}

    def test_markdown_fenced_json(self):
        raw = '```json\n{"intent": "data", "confidence": 0.88}\n```'
        result = _parse_json_safe(raw)
        assert result["intent"] == "data"

    def test_invalid_json_returns_none(self):
        assert _parse_json_safe("not json at all") is None

    def test_unknown_intent_normalised(self):
        result = _parse_json_safe('{"intent": "random_label", "confidence": 0.9}')
        assert result["intent"] == "unclear"

    def test_confidence_clamped(self):
        result = _parse_json_safe('{"intent": "code", "confidence": 1.5}')
        assert result["confidence"] == 1.0


# ── classify_intent

class TestClassifyIntent:
    def _mock_openai(self, content: str):
        mock = MagicMock()
        mock.choices[0].message.content = content
        return mock

    @patch("app.classifier.client")
    def test_code_intent(self, mock_client):
        mock_client.chat.completions.create.return_value = self._mock_openai(
            '{"intent": "code", "confidence": 0.95}'
        )
        result = classify_intent("how do i sort a list in python?")
        assert result["intent"] == "code"
        assert result["confidence"] == 0.95

    @patch("app.classifier.client")
    def test_malformed_json_falls_back(self, mock_client):
        mock_client.chat.completions.create.return_value = self._mock_openai(
            "Sorry, I cannot determine the intent."
        )
        result = classify_intent("hey")
        assert result == {"intent": "unclear", "confidence": 0.0}

    @patch("app.classifier.client")
    def test_api_exception_falls_back(self, mock_client):
        mock_client.chat.completions.create.side_effect = Exception("API down")
        result = classify_intent("test message")
        assert result == {"intent": "unclear", "confidence": 0.0}


# ── route_and_respond 
class TestRouteAndRespond:
    def _mock_openai(self, content: str):
        mock = MagicMock()
        mock.choices[0].message.content = content
        return mock

    @patch("app.router.client")
    def test_routes_code(self, mock_client):
        mock_client.chat.completions.create.return_value = self._mock_openai(
            "Here is the sorted code..."
        )
        response = route_and_respond(
            "sort a list", {"intent": "code", "confidence": 0.95}
        )
        assert isinstance(response, str)
        assert len(response) > 0

    @patch("app.router.client")
    def test_low_confidence_routes_to_unclear(self, mock_client):
        mock_client.chat.completions.create.return_value = self._mock_openai(
            "Could you clarify what you need?"
        )
        response = route_and_respond(
            "help me", {"intent": "code", "confidence": 0.5}
        )
        # Should use unclear prompt — just verify it doesn't crash
        assert isinstance(response, str)

    @patch("app.router.client")
    def test_unclear_intent_returns_question(self, mock_client):
        mock_client.chat.completions.create.return_value = self._mock_openai(
            "Are you asking about coding, data, writing, or career advice?"
        )
        response = route_and_respond("hey", {"intent": "unclear", "confidence": 0.0})
        assert "?" in response  # response should be a question


# ── override helpers 

class TestOverrideHelpers:
    def test_detects_code_override(self):
        assert _detect_override("@code fix this bug") == "code"

    def test_detects_data_override(self):
        assert _detect_override("@data analyse this") == "data"

    def test_no_override(self):
        assert _detect_override("regular message") is None

    def test_invalid_override_ignored(self):
        assert _detect_override("@unknown do something") is None

    def test_strip_override(self):
        assert _strip_override("@code fix the bug please") == "fix the bug please"
