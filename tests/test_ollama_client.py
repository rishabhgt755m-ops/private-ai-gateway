"""Unit tests for the local Ollama client."""

import io
import json
import socket
import unittest
import urllib.error
from unittest.mock import patch

from analyser.ollama_client import (
    MAX_INPUT_CHARS,
    OllamaClientError,
    query_local_model,
)


class TestOllamaClient(unittest.TestCase):

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            query_local_model("   ")

    def test_oversized_input_rejected(self):
        with self.assertRaises(ValueError):
            query_local_model("A" * (MAX_INPUT_CHARS + 1))

    def test_external_endpoint_rejected(self):
        with self.assertRaises(ValueError):
            query_local_model(
                "Test incident",
                base_url="https://api.example.com"
            )

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_valid_response(self, mock_open):
        response = {
            "response": "Possible service issue; investigate logs."
        }
        mock_open.return_value.__enter__.return_value.read.return_value = (
            json.dumps(response).encode()
        )

        result = query_local_model("Three HTTP 500 errors.")

        self.assertIn("Possible service issue", result)

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_service_unavailable(self, mock_open):
        mock_open.side_effect = urllib.error.URLError(
            "Connection refused"
        )

        with self.assertRaises(OllamaClientError):
            query_local_model("Test incident")

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_timeout(self, mock_open):
        mock_open.side_effect = socket.timeout()

        with self.assertRaises(OllamaClientError):
            query_local_model("Test incident")

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_non_json_response(self, mock_open):
        mock_open.return_value.__enter__.return_value.read.return_value = (
            b"not valid json"
        )

        with self.assertRaises(OllamaClientError):
            query_local_model("Test incident")

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_missing_response_field(self, mock_open):
        mock_open.return_value.__enter__.return_value.read.return_value = (
            b'{"done": true}'
        )

        with self.assertRaises(OllamaClientError):
            query_local_model("Test incident")


if __name__ == "__main__":
    unittest.main()


class TestOllamaSecurity(unittest.TestCase):

    def test_endpoint_bypass_rejected(self):
        malicious_urls = [
            "http://ollama:11434@external.example",
            "http://ollama:11434.evil.example",
            "http://ollama:11434/redirect",
            "https://ollama:11434",
        ]

        for url in malicious_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    query_local_model("Synthetic incident", base_url=url)

    @patch("analyser.ollama_client.urllib.request.OpenerDirector.open")
    def test_redirect_rejected(self, mock_open):
        mock_open.side_effect = urllib.error.HTTPError(
            "http://ollama:11434/api/generate",
            302,
            "Found",
            {"Location": "https://external.example"},
            None,
        )

        with self.assertRaises(OllamaClientError):
            query_local_model("Synthetic incident")
